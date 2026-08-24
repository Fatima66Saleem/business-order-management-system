from models.database import engine, Base
from models.db_models import DBProduct, DBCustomer, DBOrder, DBOrderItem

# Ye command sab tables (products, customers, orders, order_items)
# ko MySQL database "uzfa_creations_db" mein bana degi
Base.metadata.create_all(bind=engine)

print("Tables successfully created in MySQL!")
