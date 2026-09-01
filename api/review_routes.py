from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from models.database import SessionLocal
from models.db_models import DBCustomer, DBReview
from schemas.review_schema import ReviewCreate, ReviewResponse
from api.deps import get_current_user

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.get("/", response_model=list[ReviewResponse])
def get_reviews():
    db = SessionLocal()
    reviews = db.query(DBReview, DBCustomer.customer_name).join(DBCustomer).order_by(DBReview.created_at.desc()).all()
    db.close()
    return [
        {
            "id": review.id,
            "customer_id": review.customer_id,
            "customer_name": customer_name,
            "rating": review.rating,
            "comment": review.comment,
            "created_at": review.created_at,
        }
        for review, customer_name in reviews
    ]


@router.post("/", response_model=ReviewResponse, status_code=201)
def create_review(review: ReviewCreate, user: dict = Depends(get_current_user)):
    if user.get("role") != "admin" and user.get("sub") != review.customer_id:
        raise HTTPException(status_code=403, detail="You can only post a review under your own customer account")

    db = SessionLocal()
    customer = db.query(DBCustomer).filter(DBCustomer.customer_id == review.customer_id).first()
    if not customer:
        db.close()
        raise HTTPException(status_code=404, detail="Customer ID not found. Please register first.")

    new_review = DBReview(**review.model_dump())
    db.add(new_review)
    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        db.close()
        raise HTTPException(status_code=500, detail="Review could not be saved to MySQL")
    db.refresh(new_review)
    response = {
        "id": new_review.id,
        "customer_id": new_review.customer_id,
        "customer_name": customer.customer_name,
        "rating": new_review.rating,
        "comment": new_review.comment,
        "created_at": new_review.created_at,
    }
    db.close()
    return response