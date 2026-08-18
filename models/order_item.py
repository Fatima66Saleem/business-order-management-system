class OrderItem:

    def __init__(self, product, quantity, customization=None):
        self.product = product
        self.quantity = quantity
        self.customization = customization

    def get_item_total(self): # calculate the price of any product with order quantity 
        return self.product["price"] * self.quantity