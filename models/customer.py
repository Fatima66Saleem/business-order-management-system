# blue print of customer 
class Customer:
    def __init__(self, customer_id, customer_name, email, phone, address): # automatically call when an object is created 
        self.customer_id = customer_id
        self.customer_name = customer_name
        self.email = email
        self.phone = phone
        self.address = address

    # automatically call when an obect is print 
    def __str__(self): 
        return f"Name: {self.customer_name}\nEmail: {self.email}\nPhone: {self.phone}\nAddress: {self.address}"