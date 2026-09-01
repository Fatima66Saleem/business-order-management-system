import csv
import json
import io
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from models.database import SessionLocal
from models.db_models import DBProduct, DBCustomer
from utils.data_cleaner import (
    clean_product, clean_customer,
    remove_duplicate_products, remove_duplicate_customers,
    is_valid_name
)
from schemas.upload_schema import UploadSummary
from api.deps import require_admin

router = APIRouter(prefix="/admin", tags=["Admin"])


def parse_uploaded_file(file: UploadFile, content: bytes) -> list[dict]:
    """
    Reads the uploaded file's raw bytes and converts them into
    a list of dictionaries, depending on whether it's CSV or JSON.
    """
    filename = file.filename.lower()

    if filename.endswith(".json"):
        return json.loads(content)

    elif filename.endswith(".csv"):
        text = content.decode("utf-8")
        reader = csv.DictReader(io.StringIO(text))
        return list(reader)

    else:
        raise HTTPException(status_code=400, detail="Only .csv or .json files are supported")


@router.post("/upload/products", response_model=UploadSummary)
async def upload_products(file: UploadFile = File(...), admin: dict = Depends(require_admin)):
    content = await file.read()
    rows = parse_uploaded_file(file, content)

    rows = remove_duplicate_products(rows)
    rows = [clean_product(row) for row in rows]

    db = SessionLocal()
    added = 0
    updated = 0
    skipped = 0
    errors = []

    for row in rows:
        try:
            product_id = row["product_id"]
            existing = db.query(DBProduct).filter(DBProduct.product_id == product_id).first()

            if existing:
                existing.name = row["name"]
                existing.category = row["category"]
                existing.price = row["price"]
                existing.quantity = row["quantity"]
                existing.description = row.get("description", "")
                updated += 1
            else:
                new_product = DBProduct(
                    product_id=product_id,
                    name=row["name"],
                    category=row["category"],
                    price=row["price"],
                    quantity=row["quantity"],
                    description=row.get("description", "")
                )
                db.add(new_product)
                added += 1

        except KeyError as e:
            skipped += 1
            errors.append(f"Row missing required field: {e}")

    db.commit()
    db.close()

    return UploadSummary(
        total_rows=len(rows), added=added, updated=updated, skipped=skipped, errors=errors
    )


@router.post("/upload/customers", response_model=UploadSummary)
async def upload_customers(file: UploadFile = File(...), admin: dict = Depends(require_admin)):
    content = await file.read()
    rows = parse_uploaded_file(file, content)

    rows = remove_duplicate_customers(rows)
    rows = [clean_customer(row) for row in rows]

    db = SessionLocal()
    added = 0
    updated = 0
    skipped = 0
    errors = []

    for row in rows:
        try:
            if not is_valid_name(row["customer_name"]):
                skipped += 1
                errors.append(f"Skipped {row.get('customer_id', '?')}: invalid name")
                continue

            customer_id = row["customer_id"]
            existing = db.query(DBCustomer).filter(DBCustomer.customer_id == customer_id).first()

            if existing:
                existing.customer_name = row["customer_name"]
                existing.email = row["email"]
                existing.phone = row.get("phone", "")
                existing.address = row["address"]
                updated += 1
            else:
                new_customer = DBCustomer(
                    customer_id=customer_id,
                    customer_name=row["customer_name"],
                    email=row["email"],
                    phone=row.get("phone", ""),
                    address=row["address"]
                )
                db.add(new_customer)
                added += 1

        except KeyError as e:
            skipped += 1
            errors.append(f"Row missing required field: {e}")

    db.commit()
    db.close()

    return UploadSummary(
        total_rows=len(rows), added=added, updated=updated, skipped=skipped, errors=errors
    )