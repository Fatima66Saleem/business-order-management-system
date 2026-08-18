# Cleans one product's data: removes extra spaces from the name,
# standardizes the category's capitalization, and fixes the price
# and quantity using their own dedicated cleaning functions.
def clean_product(product):
    product["name"] = product["name"].strip()  # .strip() removes leading/trailing spaces
    product["category"] = product["category"].strip().title()  # .title() capitalizes the first letter of each word
    product["price"] = clean_price(product["price"])
    product["quantity"] = clean_quantity(product["quantity"])
    return product


# Converts a price (which might be a number, a numeric string,
# an invalid string like "abc", or empty) into a safe float.
# If it can't be converted, defaults to 0 instead of crashing.
def clean_price(price):
    try:
        return float(price)
    except (ValueError, TypeError):
        return 0


# Converts a quantity into a safe, non-negative integer.
# Negative or invalid values default to 0, since stock can't be negative.
def clean_quantity(quantity):
    try:
        quantity = int(quantity)
        if quantity < 0:
            return 0
        return quantity
    except (ValueError, TypeError):
        return 0


# Cleans one customer's data: standardizes the name's capitalization,
# lowercases the email (standard practice for emails), and removes
# extra spaces from the address.
def clean_customer(customer):
    customer["customer_name"] = customer["customer_name"].strip().title()
    customer["email"] = customer["email"].strip().lower()
    customer["address"] = customer["address"].strip()
    return customer


# Goes through the product list and keeps only the first occurrence
# of each product_id, removing any repeated (duplicate) records.
def remove_duplicate_products(products):
    seen_ids = []       # keeps track of IDs we've already seen
    unique_products = []  # will hold only the non-duplicate products

    for product in products:
        # check if this product's ID has NOT been seen before
        if product["product_id"] not in seen_ids:
            seen_ids.append(product["product_id"])   # remember this ID for next time
            unique_products.append(product)          # keep this product, it's new
        # if the ID WAS already in seen_ids, we do nothing here —
        # this product gets skipped because it's a duplicate

    return unique_products



# Same idea as remove_duplicate_products, but for customer_id.
def remove_duplicate_customers(customers):
    seen_ids = []
    unique_customers = []
    for customer in customers:
        if customer["customer_id"] not in seen_ids:
            seen_ids.append(customer["customer_id"])
            unique_customers.append(customer)
    return unique_customers


# Basic email format check: must contain "@" and "." and be
# long enough to be a plausible email address.
def is_valid_email(email):
    return "@" in email and "." in email and len(email) > 5


# Checks the phone number is made up of digits only and is
# at least 10 digits long.
def is_valid_phone(phone):
    return phone.isdigit() and len(phone) >= 10


# Checks the name isn't empty (after removing spaces).
def is_valid_name(name):
    return len(name.strip()) > 0