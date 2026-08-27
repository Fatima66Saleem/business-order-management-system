from pydantic import BaseModel
from typing import Optional


# Shape of one order item when creating an order
class OrderItemCreate(BaseModel):
    product_id: str
    quantity: int
    customization: Optional[str] = None


# Data required to create a new order — customer_id + a LIST of items
class OrderCreate(BaseModel):
    order_id: str
    customer_id: str
    items: list[OrderItemCreate]   # this is the "nested" part — a list of items inside


# Shape of one item in a response (includes item_total and product_name)
class OrderItemResponse(BaseModel):
    product_id: str
    product_name: Optional[str] = None
    quantity: int
    customization: Optional[str] = None
    item_total: float


# Shape of a full order response
class OrderResponse(BaseModel):
    order_id: str
    customer_id: str
    customer_name: Optional[str] = None
    status: Optional[str] = "Pending"
    created_at: Optional[str] = None
    discount: float
    subtotal: float
    total: float
    items: list[OrderItemResponse]