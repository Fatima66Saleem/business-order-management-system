from models.product import Product
from models.customer import Customer
from models.order_item import OrderItem
from models.order import Order
from utils.data_handler import load_products, load_customers, save_data
from utils.data_cleaner import clean_product, clean_customer, remove_duplicate_products, remove_duplicate_customers

products = load_products("data/products.json")
customers = load_customers("data/customers.json")

cleaned_products = []
for p in products:
    cleaned_products.append(clean_product(p))

cleaned_customers = []
for c in customers:
    cleaned_customers.append(clean_customer(c))

final_products = remove_duplicate_products(cleaned_products)
final_customers = remove_duplicate_customers(cleaned_customers)

print(f"Before removing duplicates: {len(products)} products")
print(f"After removing duplicates: {len(final_products)} products")
print()
print(f"Before removing duplicates: {len(customers)} customers")
print(f"After removing duplicates: {len(final_customers)} customers")

save_data(final_products, "data/cleaned_products.json")
save_data(final_customers, "data/cleaned_customers.json")