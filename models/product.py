class Product:
    def __init__(self, product_id, name, category, price, quantity, description):
        self.product_id = product_id
        self.name = name
        self.category = category
        self.price = price
        self.quantity = quantity
        self.description = description

    def is_available(self):
        if self.quantity > 0:
            return True
        else:
            return False

    def get_total_value(self):
        return self.price * self.quantity

    def __str__(self):
        return f"Name: {self.name}\nCategory: {self.category}\nPrice: Rs. {self.price}\nQuantity: {self.quantity}\nDescription: {self.description}"
    
    @staticmethod
    def calculate_discounted_price(price, discount_percent):
        return price - (price * discount_percent / 100)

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