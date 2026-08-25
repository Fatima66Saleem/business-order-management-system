from fastapi import APIRouter, HTTPException
from models.database import SessionLocal
from models.db_models import DBCustomer
from schemas.customer_schema import CustomerCreate, CustomerUpdate, CustomerResponse

router = APIRouter(prefix="/customers", tags=["Customers"])


# GET /customers -> list all customers
@router.get("/", response_model=list[CustomerResponse])
def get_all_customers():
    db = SessionLocal()
    customers = db.query(DBCustomer).all()
    db.close()
    return customers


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

    db.delete(customer)
    db.commit()
    db.close()
    return {"message": f"Customer {customer_id} deleted successfully"}