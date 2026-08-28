from fastapi import APIRouter, HTTPException, Query
from models.database import SessionLocal
from models.db_models import DBCustomer, DBOrder
from schemas.customer_schema import CustomerCreate, CustomerUpdate, CustomerResponse

router = APIRouter(prefix="/customers", tags=["Customers"])


# GET /customers -> list all customers
@router.get("/", response_model=list[CustomerResponse])
def get_all_customers():
    db = SessionLocal()
    customers = db.query(DBCustomer).all()
    db.close()
    return customers


@router.get("/lookup")
def lookup_customer_id(
    phone: str | None = Query(default=None, min_length=7),
    email: str | None = Query(default=None, min_length=5),
):
    if not phone and not email:
        raise HTTPException(status_code=400, detail="Enter your registered phone or email")

    db = SessionLocal()
    customer = None
    if email:
        customer = db.query(DBCustomer).filter(DBCustomer.email == email.strip()).first()
    if not customer and phone:
        customer = db.query(DBCustomer).filter(DBCustomer.phone == phone.strip()).first()
    db.close()
    if not customer:
        raise HTTPException(status_code=404, detail="No customer found with these details")
    return {"customer_id": customer.customer_id, "customer_name": customer.customer_name}


# GET /customers/{customer_id} -> get one specific customer
@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: str):
    db = SessionLocal()
    customer = db.query(DBCustomer).filter(DBCustomer.customer_id == customer_id).first()
    db.close()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


# POST /customers -> register a new customer
@router.post("/", response_model=CustomerResponse)
def create_customer(customer: CustomerCreate):
    db = SessionLocal()
    existing = db.query(DBCustomer).filter(DBCustomer.customer_id == customer.customer_id).first()
    if existing:
        db.close()
        raise HTTPException(status_code=400, detail="Customer ID already exists")

    new_customer = DBCustomer(**customer.model_dump())
    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)
    db.close()
    return new_customer


# PUT /customers/{customer_id} -> update a customer
@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(customer_id: str, updates: CustomerUpdate):
    db = SessionLocal()
    customer = db.query(DBCustomer).filter(DBCustomer.customer_id == customer_id).first()
    if not customer:
        db.close()
        raise HTTPException(status_code=404, detail="Customer not found")

    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(customer, field, value)

    db.commit()
    db.refresh(customer)
    db.close()
    return customer


# DELETE /customers/{customer_id} -> delete a customer
@router.delete("/{customer_id}")
def delete_customer(customer_id: str):
    db = SessionLocal()
    customer = db.query(DBCustomer).filter(DBCustomer.customer_id == customer_id).first()
    if not customer:
        db.close()
        raise HTTPException(status_code=404, detail="Customer not found")

    # Block deletion if this customer has existing orders, so order history
    # never ends up pointing at a deleted customer.
    has_orders = db.query(DBOrder).filter(DBOrder.customer_id == customer_id).first()
    if has_orders:
        db.close()
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete customer {customer_id}: they have existing order history."
        )

    db.delete(customer)
    db.commit()
    db.close()
    return {"message": f"Customer {customer_id} deleted successfully"}