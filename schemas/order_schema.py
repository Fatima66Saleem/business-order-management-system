from pydantic import BaseModel, Field
from typing import Optional


# Shape of one order item when creating an order
class OrderItemCreate(BaseModel):
    product_id: str
    quantity: int = Field(gt=0)
    customization: Optional[str] = None


# Data required to create a new order — customer_id + a LIST of items
class OrderCreate(BaseModel):
    order_id: str
    customer_id: str
    items: list[OrderItemCreate] = Field(min_length=1)
    source: Optional[str] = "web"  # "web" = customer checkout, "manual" = admin phone/WhatsApp order


# Shape of one item in a response (includes item_total and product_name)
class OrderItemResponse(BaseModel):
    product_id: str
    product_name: Optional[str] = None
    product_image_url: Optional[str] = None
    quantity: int
    customization: Optional[str] = None
    item_total: float


# Shape of a full order response
class OrderResponse(BaseModel):
    order_id: str
    customer_id: str
    customer_name: Optional[str] = None
    customer_email: Optional[str] = None
    customer_phone: Optional[str] = None
    delivery_city: Optional[str] = None
    delivery_address: Optional[str] = None
    status: Optional[str] = "Pending"
    admin_note: Optional[str] = None
    customer_reply: Optional[str] = None
    source: Optional[str] = "web"
    created_at: Optional[str] = None
    discount: float
    delivery_fee: float = 0
    subtotal: float
    total: float
    items: list[OrderItemResponse]
