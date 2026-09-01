from fastapi import APIRouter

from models.database import SessionLocal
from models.db_models import DBCustomer, DBOrder

router = APIRouter(prefix="/storefront", tags=["Storefront"])


@router.get("/stats")
def get_storefront_stats():
    """Return public aggregate counts without exposing customer or order records."""
    db = SessionLocal()
    try:
        return {
            "customer_count": db.query(DBCustomer).count(),
            "order_count": db.query(DBOrder).count(),
        }
    finally:
        db.close()
