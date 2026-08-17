def search_by_name(products, search_term):
    results = []
    for product in products:
        if search_term.lower() in product["name"].lower():
            results.append(product)
    return results


def search_by_category(products, category):
    results = []
    for product in products:
        if category.lower() in product["category"].lower():
            results.append(product)
    return results

def get_out_of_stock_products(products):
    out_of_stock = []
    for product in products:
        if product["quantity"] == 0:
            out_of_stock.append(product)
    return out_of_stock

def calculate_total_inventory_value(products):
    total = 0
    for product in products:
        total += product["price"] * product["quantity"]
    return total

def filter_by_price_range(products, min_price, max_price):
    results = []
    for product in products:
        if min_price <= product["price"] <= max_price:
            results.append(product)
    return results


def find_customer_by_id(customers, customer_id):
    for customer in customers:
        if customer["customer_id"] == customer_id:
            return customer
    return None

def find_product_by_id(products, product_id):
    for product in products:
        if product["product_id"] == product_id:
            return product
    return None

def get_all_categories(products):
    categories = []
    for product in products:
        if product["category"] not in categories:
            categories.append(product["category"])
    return categories

def find_customer_by_name(customers, name):
    results = []
    for customer in customers:
        if name.lower() in customer["customer_name"].lower():
            results.append(customer)
    return results

def get_low_stock_products(products, threshold=5):
    low_stock = []
    for product in products:
        if 0 < product["quantity"] <= threshold:
            low_stock.append(product)
    return low_stock


def get_category_counts(products):
    counts = {}
    for product in products:
        category = product["category"]
        if category in counts:
            counts[category] += 1
        else:
            counts[category] = 1
    return counts