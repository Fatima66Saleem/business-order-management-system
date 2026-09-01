import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError
from models.database import SessionLocal
from models.db_models import DBOrder, DBOrderItem, DBProduct, DBCustomer
from schemas.order_schema import OrderCreate, OrderResponse
from api.deps import require_admin, get_current_user
from utils.delivery import delivery_fee_for_city
from utils.email_otp import send_order_update_email

router = APIRouter(prefix="/orders", tags=["Orders"])


# Helper function that builds an order into the correct response format
def build_order_response(db, order: DBOrder) -> dict:
    items_data = []
    subtotal = 0
    for item in order.items:
        # Keep old orders readable even when their product was removed or
        # imported without a product relation.
        product_name = item.product.name if item.product else item.product_id or "Unknown product"
        product_image_url = item.product.image_url if item.product else None
        item_price = item.product.price if item.product else 0
        item_total = item_price * item.quantity
        subtotal += item_total
        items_data.append({
            "product_id": item.product_id or "UNKNOWN",
            "product_name": product_name,
            "product_image_url": product_image_url,
            "quantity": item.quantity,
            "customization": item.customization,
            "item_total": round(item_total, 2)
        })

    return {
        "order_id": order.order_id,
        "customer_id": order.customer_id,
        "customer_name": order.customer.customer_name if order.customer else "",
        "customer_email": order.customer.email if order.customer else None,
        "customer_phone": order.customer.phone if order.customer else None,
        "delivery_city": order.customer.address if order.customer else None,
        "delivery_address": order.customer.delivery_address if order.customer else None,
        "status": order.status,
        "admin_note": order.admin_note,
        "customer_reply": order.customer_reply,
        "source": order.source or "web",
        "created_at": order.created_at.isoformat() if order.created_at else None,
        "discount": round(order.discount, 2),
        "delivery_fee": round(order.delivery_fee or 0, 2),
        "subtotal": round(subtotal, 2),
        "total": round(subtotal - order.discount + (order.delivery_fee or 0), 2),
        "items": items_data
    }


# GET /orders -> list all orders
@router.get("/", response_model=list[OrderResponse])
def get_all_orders(admin: dict = Depends(require_admin)):
    db = SessionLocal()
    orders = db.query(DBOrder).all()
    result = [build_order_response(db, o) for o in orders]
    db.close()
    return result


@router.get("/mine", response_model=list[OrderResponse])
def get_my_orders(user: dict = Depends(get_current_user)):
    if user.get("role") != "customer":
        raise HTTPException(status_code=403, detail="Customer access required")
    db = SessionLocal()
    orders = db.query(DBOrder).filter(DBOrder.customer_id == user.get("sub")).all()
    result = [build_order_response(db, order) for order in orders]
    db.close()
    return result


# GET /orders/{order_id} -> get one specific order
@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: str, user: dict = Depends(get_current_user)):
    db = SessionLocal()
    order = db.query(DBOrder).filter(DBOrder.order_id == order_id).first()
    if not order:
        db.close()
        raise HTTPException(status_code=404, detail="Order not found")
    if order.status == "Cancelled" and body.status != "Cancelled":
        db.close()
        raise HTTPException(status_code=400, detail="Cancelled orders cannot be reopened because their stock has already been restored")
    if order.status == "Delivered" and body.status == "Cancelled":
        db.close()
        raise HTTPException(status_code=400, detail="Delivered orders cannot be cancelled")
    if user.get("role") != "admin" and user.get("sub") != order.customer_id:
        db.close()
        raise HTTPException(status_code=403, detail="You can only track your own orders")
    result = build_order_response(db, order)
    db.close()
    return result


# POST /orders -> create a new order
# Customers may only place orders under their own customer_id (checked
# against the JWT). Admins can place an order for any customer_id, which
# covers phone/WhatsApp orders taken on a customer's behalf.
@router.post("/", response_model=OrderResponse)
def create_order(order_data: OrderCreate, user: dict = Depends(get_current_user)):
    if user.get("role") != "admin":
        # A customer identity is established by the verified JWT, not by an
        # editable checkout field that can be stale in the browser.
        order_data.customer_id = user.get("sub")
        order_data.order_id = "O" + uuid.uuid4().hex[:12].upper()
        order_data.source = "web"

    db = SessionLocal()

    # Step 1: check that the customer exists
    customer = db.query(DBCustomer).filter(DBCustomer.customer_id == order_data.customer_id).first()
    if not customer:
        db.close()
        raise HTTPException(status_code=404, detail="Customer not found")
    if not customer.delivery_address or len(customer.delivery_address.strip()) < 8:
        db.close()
        raise HTTPException(status_code=400, detail="Add the customer's complete delivery address before placing an order")

    delivery_fee = delivery_fee_for_city(customer.address)
    if delivery_fee is None:
        db.close()
        raise HTTPException(status_code=400, detail="Set a supported Pakistan delivery city in your account before placing an order")

    # Step 2: check that the order_id isn't already in use
    existing = db.query(DBOrder).filter(DBOrder.order_id == order_data.order_id).first()
    if existing:
        db.close()
        raise HTTPException(status_code=400, detail="Order ID already exists")

    # Step 3: check every item's product and make sure there's enough stock
    requested_quantities = {}
    for item in order_data.items:
        requested_quantities[item.product_id] = requested_quantities.get(item.product_id, 0) + item.quantity

    products_cache = {}
    for product_id in sorted(requested_quantities):
        product = db.query(DBProduct).filter(DBProduct.product_id == product_id).with_for_update().first()
        if not product:
            db.close()
            raise HTTPException(status_code=404, detail=f"Product {product_id} not found")
        if product.quantity < requested_quantities[product_id]:
            db.close()
            raise HTTPException(status_code=400, detail=f"Not enough stock for {product_id}")

        products_cache[product_id] = product

    subtotal = 0
    for item in order_data.items:
        subtotal += products_cache[item.product_id].price * item.quantity

    # Step 4: calculate discount (same business rules as before)
    if subtotal > 5000:
        discount = subtotal * 0.10
    elif subtotal >= 2000:
        discount = subtotal * 0.05
    else:
        discount = 0

    # Step 5: create the order
    has_customization = any(item.customization and item.customization.strip() for item in order_data.items)
    new_order = DBOrder(
        order_id=order_data.order_id,
        customer_id=order_data.customer_id,
        discount=discount,
        delivery_fee=delivery_fee,
        status="Pending Review" if has_customization else "Pending",
        source=order_data.source or "web"
    )
    db.add(new_order)

    # Step 6: create each OrderItem and reduce the product's stock
    for item in order_data.items:
        new_item = DBOrderItem(
            order_id=order_data.order_id,
            product_id=item.product_id,
            quantity=item.quantity,
            customization=item.customization
        )
        db.add(new_item)

        # stock update
        products_cache[item.product_id].quantity -= item.quantity

    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        db.close()
        raise HTTPException(status_code=500, detail="Order could not be saved to MySQL")

    # Step 7: reload the full order and build the response
    order = db.query(DBOrder).filter(DBOrder.order_id == order_data.order_id).first()
    result = build_order_response(db, order)
    db.close()
    return result


# Schema for status update
class StatusUpdate(BaseModel):
    status: str
    admin_note: str | None = None


class CustomerReply(BaseModel):
    reply: str | None = None


# PATCH /orders/{order_id}/status -> update order status
@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_order_status(order_id: str, body: StatusUpdate, admin: dict = Depends(require_admin)):
    allowed = ["Pending", "Pending Review", "Needs Customer Reply", "Processing", "Delivered", "Cancelled"]
    if body.status not in allowed:
        raise HTTPException(status_code=400, detail=f"Status must be one of: {allowed}")

    db = SessionLocal()
    order = db.query(DBOrder).filter(DBOrder.order_id == order_id).first()
    if not order:
        db.close()
        raise HTTPException(status_code=404, detail="Order not found")

    note = (body.admin_note or "").strip()
    status = body.status
    if status == "Pending Review" and note:
        status = "Needs Customer Reply"
    if status == "Needs Customer Reply" and not note:
        db.close()
        raise HTTPException(status_code=400, detail="Add a message describing the unavailable material or suggested alternative")

    if status == "Cancelled" and order.status != "Cancelled":
        for item in order.items:
            product = db.query(DBProduct).filter(DBProduct.product_id == item.product_id).first()
            if product:
                product.quantity += item.quantity

    order.status = status
    order.admin_note = note or None
    db.commit()
    db.refresh(order)
    result = build_order_response(db, order)
    if order.customer and order.customer.email:
        try:
            send_order_update_email(order.customer.email, order.order_id, order.status, order.admin_note)
        except RuntimeError:
            pass
    db.close()
    return result


@router.post("/{order_id}/customer-reply", response_model=OrderResponse)
def accept_customer_alternative(
    order_id: str,
    body: CustomerReply,
    user: dict = Depends(get_current_user),
):
    db = SessionLocal()
    order = db.query(DBOrder).filter(DBOrder.order_id == order_id).first()
    if not order:
        db.close()
        raise HTTPException(status_code=404, detail="Order not found")
    if user.get("role") != "customer" or user.get("sub") != order.customer_id:
        db.close()
        raise HTTPException(status_code=403, detail="You can only reply to your own order")
    if order.status != "Needs Customer Reply":
        db.close()
        raise HTTPException(status_code=400, detail="This order does not need a customer response")

    order.customer_reply = (body.reply or "Alternative approved by customer").strip()[:1000]
    order.status = "Processing"
    db.commit()
    db.refresh(order)
    result = build_order_response(db, order)
    db.close()
    return result


# DELETE /orders/{order_id} -> delete an order
@router.delete("/{order_id}")
def delete_order(order_id: str, admin: dict = Depends(require_admin)):
    db = SessionLocal()
    order = db.query(DBOrder).filter(DBOrder.order_id == order_id).first()
    if not order:
        db.close()
        raise HTTPException(status_code=404, detail="Order not found")

    # Cancelled orders already restored their stock when they were cancelled.
    if order.status != "Cancelled":
        for item in order.items:
            product = db.query(DBProduct).filter(DBProduct.product_id == item.product_id).first()
            if product:
                product.quantity += item.quantity

    db.delete(order)
    db.commit()
    db.close()
    return {"message": f"Order {order_id} deleted and stock restored"}