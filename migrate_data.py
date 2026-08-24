import json
from models.database import SessionLocal
from models.db_models import DBProduct, DBCustomer, DBOrder, DBOrderItem


# ---------------------------------------------------------
# Step 1: JSON files ko load karna
# ---------------------------------------------------------
def load_json(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------
# Step 2: Duplicate orders ko handle karna
# Agar same order_id do baar aaye, to sirf AAKHRI (last) wali
# entry rakhte hain — kyunki wo zyada complete hoti hai
# (jaise customization field wali)
# ---------------------------------------------------------
def remove_duplicate_orders(orders):
    unique_orders = {}
    for order in orders:
        unique_orders[order["order_id"]] = order   # baad wali entry pehli ko overwrite kar degi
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

        # ---- Products insert karna ----
        for p in products:
            db_product = DBProduct(
                product_id=p["product_id"],
                name=p["name"],
                category=p["category"],
                price=p["price"],
                quantity=p["quantity"],
                description=p.get("description", "")
            )
            db.merge(db_product)   # merge = agar ID already hai to update, warna naya add karo

        # ---- Customers insert karna ----
        for c in customers:
            db_customer = DBCustomer(
                customer_id=c["customer_id"],
                customer_name=c["customer_name"],
                email=c["email"],
                phone=c["phone"],
                address=c["address"]
            )
            db.merge(db_customer)

        db.commit()   # products aur customers pehle commit karna zaroori hai
                       # taake orders unko foreign key se refer kar sakein

        # ---- Orders aur unke items insert karna ----
        for o in orders:
            db_order = DBOrder(
                order_id=o["order_id"],
                customer_id=o["customer_id"],
                discount=o.get("discount", 0)
            )
            db.merge(db_order)
            db.commit()   # order pehle commit, taake order_items usko refer kar sakein

            for item in o["items"]:
                db_item = DBOrderItem(
                    order_id=o["order_id"],
                    product_id=item["product_id"],
                    quantity=item["quantity"],
                    customization=item.get("customization")
                )
                db.add(db_item)

        db.commit()
        print("✅ Migration complete! Sara data MySQL mein chala gaya.")

    except Exception as e:
        db.rollback()
        print(f"❌ Migration mein error aaya: {e}")

    finally:
        db.close()


if __name__ == "__main__":
    migrate()