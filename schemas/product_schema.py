from pydantic import BaseModel, Field
from typing import Optional


class ProductImageResponse(BaseModel):
    id: int
    image_url: str


# Schema for the data required to create a NEW product
class ProductCreate(BaseModel):
    product_id: str = Field(min_length=1, max_length=20)
    name: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=50)
    price: float = Field(ge=0)
    quantity: int = Field(ge=0)
    description: Optional[str] = Field(default=None, max_length=1000)
    image_url: Optional[str] = Field(default=None, max_length=255)


# Schema for updating a product (all fields optional,
# since you might only update price or quantity)
class ProductUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    category: Optional[str] = Field(default=None, min_length=1, max_length=50)
    price: Optional[float] = Field(default=None, ge=0)
    quantity: Optional[int] = Field(default=None, ge=0)
    description: Optional[str] = Field(default=None, max_length=1000)
    image_url: Optional[str] = Field(default=None, max_length=255)


# Schema for the shape of a product when returned in a response
class ProductResponse(BaseModel):
    product_id: str
    name: str
    category: str
    price: float
    quantity: int
    description: Optional[str] = None
    image_url: Optional[str] = None
    image_urls: list[str] = Field(default_factory=list)
    image_items: list[ProductImageResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True   # allows converting a SQLAlchemy object directly into this Pydantic model