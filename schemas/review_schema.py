from datetime import datetime

from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    customer_id: str
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=5, max_length=1000)


class ReviewResponse(BaseModel):
    id: int
    customer_id: str
    customer_name: str
    rating: int
    comment: str
    created_at: datetime | None = None
