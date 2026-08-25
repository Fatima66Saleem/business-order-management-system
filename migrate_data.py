import json
from models.database import SessionLocal
from models.db_models import DBProduct, DBCustomer, DBOrder, DBOrderItem


# ---------------------------------------------------------
# Step 1: Load JSON files
# ---------------------------------------------------------
def load_json(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------
# Step 2: Handle duplicate orders
# If the same order_id appears twice, keep only the LAST
# entry — it's usually the more complete one
# (e.g. the one with a customization field)
# ---------------------------------------------------------
def remove_duplicate_orders(orders):
    unique_orders = {}
    for order in orders:
        unique_orders[order["order_id"]] = order   # later entry overwrites the earlier one
    return list(unique_orders.values())


# ---------------------------------------------------------
# Step 3: Migration function
# ---------------------------------------------------------
def migrate():
    db = SessionLocal()

    try:
        products = load_json("data/cleaned_products.json")
        customers = load_json("data/cleaned_customers.json")
        orders = load_json("data/orders.json")
        orders = remove_duplicate_orders(orders)

        # ---- Insert products ----
        for p in products:
            db_product = DBProduct(
                product_id=p["product_id"],
                name=p["name"],
                category=p["category"],
                price=p["price"],
                quantity=p["quantity"],
                description=p.get("description", "")
            )
            db.merge(db_product)   # merge = update if the ID already exists, otherwise insert new

        # ---- Insert customers ----
        for c in customers:
            db_customer = DBCustomer(
                customer_id=c["customer_id"],
                customer_name=c["customer_name"],
                email=c["email"],
                phone=c["phone"],
                address=c["address"]
            )
            db.merge(db_customer)

        db.commit()   # products and customers must be committed first
                       # so orders can reference them via foreign key

        # ---- Insert orders and their items ----
        for o in orders:
            db_order = DBOrder(
                order_id=o["order_id"],
                customer_id=o["customer_id"],
                discount=o.get("discount", 0)
            )
            db.merge(db_order)
            db.commit()   # commit the order first, so order_items can reference it

            for item in o["items"]:
                db_item = DBOrderItem(
                    order_id=o["order_id"],
                    product_id=item["product_id"],
                    quantity=item["quantity"],
                    customization=item.get("customization")
                )
                db.add(db_item)

        db.commit()
        print("✅ Migration complete! All data has been moved to MySQL.")

    except Exception as e:
        db.rollback()
        print(f"❌ Migration failed with error: {e}")

    finally:
        db.close()


if __name__ == "__main__":
    migrate()