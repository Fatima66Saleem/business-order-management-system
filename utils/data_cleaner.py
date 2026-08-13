def clean_product(product):
    product["name"] = product["name"].strip()
    product["category"] = product["category"].strip().title()
    product["price"] = clean_price(product["price"])
    product["quantity"] = clean_quantity(product["quantity"])
    return product

def clean_price(price):
    try:
        return float(price)
    except (ValueError, TypeError):
        return 0

def clean_quantity(quantity):
    try:
        quantity = int(quantity)
        if quantity < 0:
            return 0
        return quantity
    except (ValueError, TypeError):
        return 0


def clean_customer(customer):
    customer["customer_name"] = customer["customer_name"].strip().title()
    customer["email"] = customer["email"].strip().lower()
    customer["address"] = customer["address"].strip()
    return customer


# remove duplicate product ids
def remove_duplicate_products(products):
    seen_ids = []
    unique_products = []
    for product in products:
        if product["product_id"] not in seen_ids:
            seen_ids.append(product["product_id"])
            unique_products.append(product)
    return unique_products

def remove_duplicate_customers(customers):
    seen_ids = []
    unique_customers = []
    for customer in customers:
        if customer["customer_id"] not in seen_ids:
            seen_ids.append(customer["customer_id"])
            unique_customers.append(customer)
    return unique_customers

def is_valid_email(email):
    return "@" in email and "." in email and len(email) > 5


def is_valid_phone(phone):
    return phone.isdigit() and len(phone) >= 10


def is_valid_name(name):
    return len(name.strip()) > 0