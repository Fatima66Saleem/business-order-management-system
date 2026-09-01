from pydantic import BaseModel
from typing import Optional


# Data required to register a new customer
class CustomerCreate(BaseModel):
    customer_id: str
    customer_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    delivery_address: Optional[str] = None


# Data allowed when updating a customer (all fields optional)
class CustomerUpdate(BaseModel):
    customer_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    delivery_address: Optional[str] = None


# Shape of a customer returned in a response
class CustomerResponse(BaseModel):
    customer_id: str
    customer_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    delivery_address: Optional[str] = None

    class Config:
        from_attributes = True