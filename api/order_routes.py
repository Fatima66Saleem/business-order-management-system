from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from models.database import SessionLocal
from models.db_models import DBOrder, DBOrderItem, DBProduct, DBCustomer
from schemas.order_schema import OrderCreate, OrderResponse

router = APIRouter(prefix="/orders", tags=["Orders"])


# Helper function that builds an order into the correct response format
def build_order_response(db, order: DBOrder) -> dict:
    items_data = []
    subtotal = 0
    for item in order.items:
        item_total = item.product.price * item.quantity
        subtotal += item_total
        items_data.append({
            "product_id": item.product_id,
            "product_name": item.product.name,
            "quantity": item.quantity,
            "customization": item.customization,
            "item_total": round(item_total, 2)
        })

    return {
        "order_id": order.order_id,
        "customer_id": order.customer_id,
        "customer_name": order.customer.customer_name if order.customer else "",
        "status": order.status,
        "created_at": order.created_at.isoformat() if order.created_at else None,
        "discount": round(order.discount, 2),
        "subtotal": round(subtotal, 2),
        "total": round(subtotal - order.discount, 2),
        "items": items_data
    }


# GET /orders -> list all orders
@router.get("/", response_model=list[OrderResponse])
def get_all_orders():
    db = SessionLocal()
    orders = db.query(DBOrder).all()
    result = [build_order_response(db, o) for o in orders]
    db.close()
    return result


# GET /orders/{order_id} -> get one specific order
@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: str):
    db = SessionLocal()
    order = db.query(DBOrder).filter(DBOrder.order_id == order_id).first()
    if not order:
        db.close()
        raise HTTPException(status_code=404, detail="Order not found")
    result = build_order_response(db, order)
    db.close()
    return result


# POST /orders -> create a new order
@router.post("/", response_model=OrderResponse)
def create_order(order_data: OrderCreate):
    db = SessionLocal()

    # Step 1: check that the customer exists
    customer = db.query(DBCustomer).filter(DBCustomer.customer_id == order_data.customer_id).first()
    if not customer:
        db.close()
        raise HTTPException(status_code=404, detail="Customer not found")

    # Step 2: check that the order_id isn't already in use
    existing = db.query(DBOrder).filter(DBOrder.order_id == order_data.order_id).first()
    if existing:
        db.close()
        raise HTTPException(status_code=400, detail="Order ID already exists")

    # Step 3: check every item's product and make sure there's enough stock
    subtotal = 0
    products_cache = {}   # avoids querying the same product more than once

    for item in order_data.items:
        product = db.query(DBProduct).filter(DBProduct.product_id == item.product_id).first()
        if not product:
            db.close()
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        if product.quantity < item.quantity:
            db.close()
            raise HTTPException(status_code=400, detail=f"Not enough stock for {item.product_id}")

        products_cache[item.product_id] = product
        subtotal += product.price * item.quantity

    # Step 4: calculate discount (same business rules as before)
    if subtotal > 5000:
        discount = subtotal * 0.10
    elif subtotal >= 2000:
        discount = subtotal * 0.05
    else:
        discount = 0

    # Step 5: create the order
    new_order = DBOrder(
        order_id=order_data.order_id,
        customer_id=order_data.customer_id,
        discount=discount,
        status="Pending"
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

    db.commit()

    # Step 7: reload the full order and build the response
    order = db.query(DBOrder).filter(DBOrder.order_id == order_data.order_id).first()
    result = build_order_response(db, order)
    db.close()
    return result


# Schema for status update
class StatusUpdate(BaseModel):
    status: str


# PATCH /orders/{order_id}/status -> update order status
@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_order_status(order_id: str, body: StatusUpdate):
    allowed = ["Pending", "Processing", "Delivered", "Cancelled"]
    if body.status not in allowed:
        raise HTTPException(status_code=400, detail=f"Status must be one of: {allowed}")

    db = SessionLocal()
    order = db.query(DBOrder).filter(DBOrder.order_id == order_id).first()
    if not order:
        db.close()
        raise HTTPException(status_code=404, detail="Order not found")

    order.status = body.status
    db.commit()
    db.refresh(order)
    result = build_order_response(db, order)
    db.close()
    return result


# DELETE /orders/{order_id} -> delete an order
@router.delete("/{order_id}")
def delete_order(order_id: str):
    db = SessionLocal()
    order = db.query(DBOrder).filter(DBOrder.order_id == order_id).first()
    if not order:
        db.close()
        raise HTTPException(status_code=404, detail="Order not found")

    # Restore stock for each item
    for item in order.items:
        product = db.query(DBProduct).filter(DBProduct.product_id == item.product_id).first()
        if product:
            product.quantity += item.quantity

    db.delete(order)
    db.commit()
    db.close()
    return {"message": f"Order {order_id} deleted and stock restored"}



# GET /orders -> list all orders
@router.get("/", response_model=list[OrderResponse])
def get_all_orders():
    db = SessionLocal()
    orders = db.query(DBOrder).all()
    result = [build_order_response(db, o) for o in orders]
    db.close()
    return result


# GET /orders/{order_id} -> get one specific order
@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: str):
    db = SessionLocal()
    order = db.query(DBOrder).filter(DBOrder.order_id == order_id).first()
    if not order:
        db.close()
        raise HTTPException(status_code=404, detail="Order not found")
    result = build_order_response(db, order)
    db.close()
    return result


# POST /orders -> create a new order
@router.post("/", response_model=OrderResponse)
def create_order(order_data: OrderCreate):
    db = SessionLocal()

    # Step 1: check that the customer exists
    customer = db.query(DBCustomer).filter(DBCustomer.customer_id == order_data.customer_id).first()
    if not customer:
        db.close()
        raise HTTPException(status_code=404, detail="Customer not found")

    # Step 2: check that the order_id isn't already in use
    existing = db.query(DBOrder).filter(DBOrder.order_id == order_data.order_id).first()
    if existing:
        db.close()
        raise HTTPException(status_code=400, detail="Order ID already exists")

    # Step 3: check every item's product and make sure there's enough stock
    subtotal = 0
    products_cache = {}   # avoids querying the same product more than once

    for item in order_data.items:
        product = db.query(DBProduct).filter(DBProduct.product_id == item.product_id).first()
        if not product:
            db.close()
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        if product.quantity < item.quantity:
            db.close()
            raise HTTPException(status_code=400, detail=f"Not enough stock for {item.product_id}")

        products_cache[item.product_id] = product
        subtotal += product.price * item.quantity

    # Step 4: calculate discount (same business rules as before)
    if subtotal > 5000:
        discount = subtotal * 0.10
    elif subtotal >= 2000:
        discount = subtotal * 0.05
    else:
        discount = 0

    # Step 5: create the order
    new_order = DBOrder(
        order_id=order_data.order_id,
        customer_id=order_data.customer_id,
        discount=discount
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

    db.commit()

    # Step 7: reload the full order and build the response
    order = db.query(DBOrder).filter(DBOrder.order_id == order_data.order_id).first()
    result = build_order_response(db, order)
    db.close()
    return result