class Customer:
    def __init__(self, customer_id, customer_name, email, phone, address):
        self.customer_id = customer_id
        self.customer_name = customer_name
        self.email = email
        self.phone = phone
        self.address = address

    def show_details(self):
        print(f"Name: {self.customer_name}\nEmail: {self.email}\nPhone: {self.phone}\nAddress: {self.address}")