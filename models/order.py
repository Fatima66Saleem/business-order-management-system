class Order:
    def __init__(self, order_id, customer):
        self.order_id = order_id
        self.customer = customer
        self.items = []
        self.discount = 0

    def add_item(self, order_item):
        self.items.append(order_item)

    def calculate_subtotal(self):
        subtotal = 0
        for item in self.items:
            subtotal += item.get_item_total()
        return subtotal

    def calculate_discount(self):
        subtotal = self.calculate_subtotal()
        if subtotal > 5000:
            self.discount = subtotal * 0.10
        elif subtotal >= 2000:
            self.discount = subtotal * 0.05
        else:
            self.discount = 0
        return self.discount

    def calculate_total(self):
        subtotal = self.calculate_subtotal()
        discount = self.calculate_discount()
        return subtotal - discount

    def print_summary(self):
        print(f"Order ID: {self.order_id}")
        print(f"Customer: {self.customer['customer_name']}")
        print("Items:")
        for item in self.items:
            print(f"  {item.product['name']} x {item.quantity} = Rs. {item.get_item_total()}")
        print(f"Subtotal: Rs. {self.calculate_subtotal()}")
        print(f"Discount: Rs. {self.calculate_discount()}")
        print(f"Total: Rs. {self.calculate_total()}")