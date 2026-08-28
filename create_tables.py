from models.database import engine, Base
from models.db_models import DBProduct, DBCustomer, DBOrder, DBOrderItem, DBReview, DBProductImage

# This creates all tables (products, customers, orders, order_items, reviews)
# in the MySQL database "uzfa_creations_db"
Base.metadata.create_all(bind=engine)

print("Tables successfully created in MySQL!")