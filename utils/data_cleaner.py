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