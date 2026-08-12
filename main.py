from models.product import Product
from models.customer import Customer
from models.order_item import OrderItem
from models.order import Order
from utils.data_handler import load_products, load_customers
from utils.data_cleaner import clean_product, clean_customer


products = load_products("data/products.json")
customers = load_customers("data/customers.json")

for product in products:
    cleaned = clean_product(product)
    print(cleaned)
for customer in customers:
    cleaned_customer = clean_customer(customer)
    print(cleaned_customer)