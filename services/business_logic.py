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