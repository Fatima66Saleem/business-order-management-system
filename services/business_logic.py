# Finds products whose name contains the search term (case-insensitive).
# Returns a list because multiple products can match.
def search_by_name(products, search_term):
    results = []
    for product in products:
        if search_term.lower() in product["name"].lower():
            results.append(product)
    return results


# Same idea as search_by_name, but matches against the category field.
def search_by_category(products, category):
    results = []
    for product in products:
        if category.lower() in product["category"].lower():
            results.append(product)
    return results


# Returns all products whose quantity is exactly 0 (completely sold out).
def get_out_of_stock_products(products):
    out_of_stock = []
    for product in products:
        if product["quantity"] == 0:
            out_of_stock.append(product)
    return out_of_stock


# Adds up (price x quantity) for every product to get the total
# value of everything currently in stock.
def calculate_total_inventory_value(products):
    total = 0
    for product in products:
        total += product["price"] * product["quantity"]
    return total


# Returns products whose price falls between min_price and max_price
# (inclusive on both ends).
def filter_by_price_range(products, min_price, max_price):
    results = []
    for product in products:
        if min_price <= product["price"] <= max_price:
            results.append(product)
    return results


# Looks up a single customer by their exact ID.
# IDs are unique, so this returns one customer (or None if not found) —
# not a list, unlike the search functions above.
def find_customer_by_id(customers, customer_id):
    for customer in customers:
        if customer["customer_id"] == customer_id:
            return customer
    return None


# Same idea as find_customer_by_id, but for products.
def find_product_by_id(products, product_id):
    for product in products:
        if product["product_id"] == product_id:
            return product
    return None


# Builds a list of every unique category found in the products list.
# Uses the same "seen it before, skip it" pattern as duplicate removal.
def get_all_categories(products):
    categories = []
    for product in products:
        if product["category"] not in categories:
            categories.append(product["category"])
    return categories


# Finds customers whose name contains the given text (case-insensitive).
# Returns a list because names aren't unique — more than one customer
# could share the same name.
def find_customer_by_name(customers, name):
    results = []
    for customer in customers:
        if name.lower() in customer["customer_name"].lower():
            results.append(customer)
    return results


# Returns products that are low on stock: quantity is above 0
# (not completely out of stock) but at or below the threshold.
# threshold=5 is a default — can be overridden if called with a
# different number.
def get_low_stock_products(products, threshold=5):
    low_stock = []
    for product in products:
        if 0 < product["quantity"] <= threshold:
            low_stock.append(product)
    return low_stock


# Counts how many products belong to each category.
# Returns a dictionary like {"Snack Bouquet": 2, "Resin Art": 2, ...}
def get_category_counts(products):
    counts = {}
    for product in products:
        category = product["category"]
        if category in counts:
            counts[category] += 1   # already seen this category, add 1
        else:
            counts[category] = 1    # first time seeing this category
    return counts