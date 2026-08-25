from fastapi import APIRouter, HTTPException
from models.database import SessionLocal
from models.db_models import DBProduct
from schemas.product_schema import ProductCreate, ProductUpdate, ProductResponse

router = APIRouter(prefix="/products", tags=["Products"])


# GET /products -> list all products
@router.get("/", response_model=list[ProductResponse])
def get_all_products():
    db = SessionLocal()
    products = db.query(DBProduct).all()
    db.close()
    return products


# GET /products/{product_id} -> get one specific product
@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: str):
    db = SessionLocal()
    product = db.query(DBProduct).filter(DBProduct.product_id == product_id).first()
    db.close()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


# POST /products -> create a new product
@router.post("/", response_model=ProductResponse)
def create_product(product: ProductCreate):
    db = SessionLocal()
    existing = db.query(DBProduct).filter(DBProduct.product_id == product.product_id).first()
    if existing:
        db.close()
        raise HTTPException(status_code=400, detail="Product ID already exists")

    new_product = DBProduct(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    db.close()
    return new_product


# PUT /products/{product_id} -> update a product
@router.put("/{product_id}", response_model=ProductResponse)
def update_product(product_id: str, updates: ProductUpdate):
    db = SessionLocal()
    product = db.query(DBProduct).filter(DBProduct.product_id == product_id).first()
    if not product:
        db.close()
        raise HTTPException(status_code=404, detail="Product not found")

    # Only update the fields the user actually sent
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    db.close()
    return product


# DELETE /products/{product_id} -> delete a product
@router.delete("/{product_id}")
def delete_product(product_id: str):
    db = SessionLocal()
    product = db.query(DBProduct).filter(DBProduct.product_id == product_id).first()
    if not product:
        db.close()
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()
    db.close()
    return {"message": f"Product {product_id} deleted successfully"}