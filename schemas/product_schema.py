from pydantic import BaseModel, Field
from typing import Optional


class ProductImageResponse(BaseModel):
    id: int
    image_url: str


# Schema for the data required to create a NEW product
class ProductCreate(BaseModel):
    product_id: str
    name: str
    category: str
    price: float
    quantity: int
    description: Optional[str] = None
    image_url: Optional[str] = None
    image_urls: list[str] = Field(default_factory=list)


# Schema for updating a product (all fields optional,
# since you might only update price or quantity)
class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = None
    quantity: Optional[int] = None
    description: Optional[str] = None
    image_url: Optional[str] = None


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