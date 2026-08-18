class Order:
    # automatically call when an object is created
    def __init__(self, order_id, customer):
        self.order_id = order_id
        self.customer = customer # customer is the object of customer class => composition
        self.items = [] # blank list of items 
        self.discount = 0 # at start discount is 0

    def add_item(self, order_item):
        self.items.append(order_item) # append the oderitem = product  in items list 

    def calculate_subtotal(self): 
        subtotal = 0
        for item in self.items:  
            subtotal += item.get_item_total() # get_item_total(product.price * quantity) + subtotal
        return subtotal

    def calculate_discount(self):
        subtotal = self.calculate_subtotal()
        if subtotal > 5000:
            self.discount = subtotal * 0.10 # if subtotal is greater then 5000 then apply  10% discount
        elif subtotal >= 2000: # if subtotal is greater then and equal to 2000 then apply  5% discount
            self.discount = subtotal * 0.05
        else:
            self.discount = 0 # othervise discountis 0
        return self.discount 

    def calculate_total(self):
        subtotal = self.calculate_subtotal()
        discount = self.calculate_discount()
        return subtotal - discount  # total = subtotal - discount

    def print_summary(self): # print details of order

        print(f"Order ID: {self.order_id}")
        print(f"Customer: {self.customer['customer_name']}")
        print("Items:")
        for item in self.items:
            line = f"  {item.product['name']} x {item.quantity} = Rs. {item.get_item_total()}"
            if item.customization:
                line += f" (Customization: {item.customization})"
            print(line)
        print(f"Subtotal: Rs. {self.calculate_subtotal()}")
        print(f"Discount: Rs. {self.calculate_discount()}")
        print(f"Total: Rs. {self.calculate_total()}")

    def to_dict(self):
        items_list = []
        for item in self.items:
            items_list.append({
                "product_id": item.product["product_id"],
                "product_name": item.product["name"],
                "quantity": item.quantity,
                "customization": item.customization,
                "item_total": item.get_item_total()
            })

            return {
                "order_id": self.order_id,
                "customer_id": self.customer["customer_id"],
                "customer_name": self.customer["customer_name"],
                "items": items_list,
                "subtotal": self.calculate_subtotal(),
                "discount": self.calculate_discount(),
                "total": self.calculate_total()
            }