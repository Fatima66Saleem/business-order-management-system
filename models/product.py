class Product:
    # Constructor — runs automatically when a new Product is created.
    # Sets up all the basic details for one product.
    def __init__(self, product_id, name, category, price, quantity, description):
        self.product_id = product_id
        self.name = name
        self.category = category
        self.price = price
        self.quantity = quantity
        self.description = description

    # Checks if this product still has stock left.
    # Returns True if quantity > 0, otherwise False.
    def is_available(self):
        if self.quantity > 0:
            return True
        else:
            return False

    # Calculates how much this product's total stock is worth
    # (price multiplied by quantity).
    def get_total_value(self):
        return self.price * self.quantity

    # Runs automatically when we print() a Product object.
    # Returns a readable, multi-line description of the product.
    def __str__(self):
        return f"Name: {self.name}\nCategory: {self.category}\nPrice: Rs. {self.price}\nQuantity: {self.quantity}\nDescription: {self.description}"

    # Static method — not linked to any single product (no 'self').
    # Just a simple calculator: give it any price and any discount
    # percentage, and it returns the discounted price.
    # Example use: giving one product a temporary sale discount,
    # like "15% off Rose Bouquet this week".
    @staticmethod
    def calculate_discounted_price(price, discount_percent):
        return price - (price * discount_percent / 100)

    # Class method — an alternate way to create a Product.
    # Instead of typing out Product(data["product_id"], data["name"], ...)
    # every time, this takes a dictionary (like one product record from
    # our JSON file) and builds a full Product object from it in one step.
    @classmethod
    def from_dict(cls, data):
        return cls(
            data["product_id"],
            data["name"],
            data["category"],
            data["price"],
            data["quantity"],
            data["description"]
        )