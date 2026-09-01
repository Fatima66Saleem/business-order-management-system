from models.database import engine, Base
from models.db_models import DBProduct, DBCustomer, DBOrder, DBOrderItem, DBReview, DBProductImage, DBEmailVerificationCode

# This creates all tables (products, product_images, customers, orders,
# order_items, reviews, and email_verification_codes)
# in the MySQL database "uzfa_creations_db"
Base.metadata.create_all(bind=engine)

print("Tables successfully created in MySQL!")