
from utils.data_handler import load_products, load_customers, save_data
from utils.data_cleaner import clean_product, clean_customer, remove_duplicate_products, remove_duplicate_customers
from services.business_logic import search_by_name, search_by_category, get_out_of_stock_products, calculate_total_inventory_value, filter_by_price_range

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

print("\nSearch 'bouquet':")
for p in search_by_name(final_products, "bouquet"):
    print(p["name"])

print("\nSearch category 'Resin Art':")
for p in search_by_category(final_products, "Resin Art"):
    print(p["name"])

print("\nOut of stock:")
for p in get_out_of_stock_products(final_products):
    print(p["name"])

print("\nTotal inventory value:", calculate_total_inventory_value(final_products))

print("\nProducts between Rs. 500-1000:")
for p in filter_by_price_range(final_products, 500, 1000):
    print(p["name"], "-", p["price"])