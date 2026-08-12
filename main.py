from models.product import Product
from models.customer import Customer
from models.order_item import OrderItem
from models.order import Order
from utils.data_handler import load_products, load_customers

products = load_products("data/products.json")
customers = load_customers("data/customers.json")

print(products)
print(customers)