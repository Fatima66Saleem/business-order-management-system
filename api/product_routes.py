import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import selectinload
from models.database import SessionLocal
from models.db_models import DBProduct, DBOrderItem, DBProductImage
from schemas.product_schema import ProductCreate, ProductUpdate, ProductResponse
from api.deps import require_admin

router = APIRouter(prefix="/products", tags=["Products"])
UPLOAD_DIR = Path("uploads/products")
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


def product_query(db):
    return db.query(DBProduct).options(selectinload(DBProduct.images))


@router.get("/reports/summary")
def get_product_summary():
    db = SessionLocal()
    products = product_query(db).all()
    db.close()
    category_counts = {}
    for product in products:
        category_counts[product.category] = category_counts.get(product.category, 0) + 1
    return {
        "total_products": len(products),
        "inventory_value": round(sum(product.price * product.quantity for product in products), 2),
        "category_counts": category_counts,
        "out_of_stock": sum(product.quantity == 0 for product in products),
        "low_stock": sum(0 < product.quantity <= 5 for product in products),
    }


@router.get("/reports/filter", response_model=list[ProductResponse])
def filter_products(
    stock: str | None = Query(default=None, pattern="^(out|low)$"),
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
):
    db = SessionLocal()
    query = product_query(db)
    if stock == "out":
        query = query.filter(DBProduct.quantity == 0)
    elif stock == "low":
        query = query.filter(DBProduct.quantity > 0, DBProduct.quantity <= 5)
    if min_price is not None:
        query = query.filter(DBProduct.price >= min_price)
    if max_price is not None:
        query = query.filter(DBProduct.price <= max_price)
    products = query.all()
    db.close()
    return products


# GET /products -> list all products
@router.get("/", response_model=list[ProductResponse])
def get_all_products():
    db = SessionLocal()
    products = product_query(db).all()
    db.close()
    return products


# GET /products/{product_id} -> get one specific product
@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: str):
    db = SessionLocal()
    product = product_query(db).filter(DBProduct.product_id == product_id).first()
    db.close()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("/{product_id}/image", response_model=ProductResponse)
async def upload_product_image(product_id: str, image: UploadFile = File(...), admin: dict = Depends(require_admin)):
    db = SessionLocal()
    product = product_query(db).filter(DBProduct.product_id == product_id).first()
    if not product:
        db.close()
        raise HTTPException(status_code=404, detail="Product not found")
    if image.content_type not in ALLOWED_IMAGE_TYPES:
        db.close()
        raise HTTPException(status_code=400, detail="Only JPG, PNG, WEBP, or GIF images are allowed")

    content = await image.read()
    if len(content) > 5 * 1024 * 1024:
        db.close()
        raise HTTPException(status_code=400, detail="Image must be smaller than 5 MB")

    extension = Path(image.filename or "image.jpg").suffix.lower() or ".jpg"
    filename = f"{uuid.uuid4().hex}{extension}"
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    (UPLOAD_DIR / filename).write_bytes(content)
    old_image_url = product.image_url
    product.image_url = f"/uploads/products/{filename}"
    db.commit()
    db.refresh(product)
    product = product_query(db).filter(DBProduct.product_id == product_id).first()
    old_image_is_in_gallery = bool(old_image_url and db.query(DBProductImage).filter(
        DBProductImage.product_id == product_id,
        DBProductImage.image_url == old_image_url,
    ).first())
    db.close()
    if old_image_url and not old_image_is_in_gallery:
        old_file = Path(old_image_url.lstrip("/"))
        if old_file.is_file():
            old_file.unlink()
    return product


@router.post("/{product_id}/gallery", response_model=ProductResponse)
async def upload_product_gallery(product_id: str, images: list[UploadFile] = File(...), admin: dict = Depends(require_admin)):
    db = SessionLocal()
    product = product_query(db).filter(DBProduct.product_id == product_id).first()
    if not product:
        db.close()
        raise HTTPException(status_code=404, detail="Product not found")
    if not images or len(images) > 10:
        db.close()
        raise HTTPException(status_code=400, detail="Upload between 1 and 10 images")

    saved_files = []
    try:
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        for image in images:
            if image.content_type not in ALLOWED_IMAGE_TYPES:
                raise HTTPException(status_code=400, detail="Only JPG, PNG, WEBP, or GIF images are allowed")
            content = await image.read()
            if len(content) > 5 * 1024 * 1024:
                raise HTTPException(status_code=400, detail="Each image must be smaller than 5 MB")
            extension = Path(image.filename or "image.jpg").suffix.lower() or ".jpg"
            filename = f"{uuid.uuid4().hex}{extension}"
            file_path = UPLOAD_DIR / filename
            file_path.write_bytes(content)
            saved_files.append(file_path)
            db.add(DBProductImage(product_id=product_id, image_url=f"/uploads/products/{filename}", sort_order=len(product.images) + len(saved_files)))

        if not product.image_url:
            product.image_url = f"/uploads/products/{saved_files[0].name}"
        db.commit()
        db.refresh(product)
        product = product_query(db).filter(DBProduct.product_id == product_id).first()
    except HTTPException:
        db.rollback()
        db.close()
        for file_path in saved_files:
            file_path.unlink(missing_ok=True)
        raise
    except Exception:
        db.rollback()
        db.close()
        for file_path in saved_files:
            file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail="Gallery could not be saved to MySQL")
    db.close()
    return product


@router.delete("/{product_id}/gallery/{image_id}")
def delete_product_gallery_image(product_id: str, image_id: int, admin: dict = Depends(require_admin)):
    db = SessionLocal()
    image = db.query(DBProductImage).filter(
        DBProductImage.id == image_id,
        DBProductImage.product_id == product_id,
    ).first()
    if not image:
        db.close()
        raise HTTPException(status_code=404, detail="Gallery image not found")

    image_path = Path(image.image_url.lstrip("/"))
    product = db.query(DBProduct).filter(DBProduct.product_id == product_id).first()
    if product and product.image_url == image.image_url:
        remaining = db.query(DBProductImage).filter(
            DBProductImage.product_id == product_id,
            DBProductImage.id != image_id,
        ).order_by(DBProductImage.sort_order).first()
        product.image_url = remaining.image_url if remaining else None
    db.delete(image)
    db.commit()
    db.close()
    if image_path.is_file():
        image_path.unlink()
    return {"message": "Gallery image deleted"}


# POST /products -> create a new product
@router.post("/", response_model=ProductResponse)
def create_product(product: ProductCreate, admin: dict = Depends(require_admin)):
    db = SessionLocal()
    existing = db.query(DBProduct).filter(DBProduct.product_id == product.product_id).first()
    if existing:
        db.close()
        raise HTTPException(status_code=400, detail="Product ID already exists")

    new_product = DBProduct(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    new_product = product_query(db).filter(DBProduct.product_id == new_product.product_id).first()
    db.close()
    return new_product


# PUT /products/{product_id} -> update a product
@router.put("/{product_id}", response_model=ProductResponse)
def update_product(product_id: str, updates: ProductUpdate, admin: dict = Depends(require_admin)):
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
    product = product_query(db).filter(DBProduct.product_id == product_id).first()
    db.close()
    return product


# DELETE /products/{product_id} -> delete a product
@router.delete("/{product_id}")
def delete_product(product_id: str, admin: dict = Depends(require_admin)):
    db = SessionLocal()
    product = db.query(DBProduct).filter(DBProduct.product_id == product_id).first()
    if not product:
        db.close()
        raise HTTPException(status_code=404, detail="Product not found")

    # Block deletion if this product is used in any existing order.
    # Deleting it anyway would either fail the FK constraint (MySQL) or
    # silently null out order_items.product_id and crash order responses later.
    in_use = db.query(DBOrderItem).filter(DBOrderItem.product_id == product_id).first()
    if in_use:
        db.close()
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete product {product_id}: it appears in one or more existing orders. "
                   f"Set its quantity to 0 instead if it's no longer sold."
        )

    db.delete(product)
    db.commit()
    db.close()
    return {"message": f"Product {product_id} deleted successfully"}