from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from models.database import Base


class DBProduct(Base):
    __tablename__ = "products"

    product_id = Column(String(20), primary_key=True)   # jaise "P001"
    name = Column(String(100), nullable=False)
    category = Column(String(50))
    price = Column(Float, nullable=False)
    quantity = Column(Integer, default=0)
    description = Column(Text)

    order_items = relationship("DBOrderItem", back_populates="product")

    def is_available(self):
        return self.quantity > 0

    def get_total_value(self):
        return self.price * self.quantity

    def __str__(self):
        return f"Name: {self.name}\nCategory: {self.category}\nPrice: Rs. {self.price}\nQuantity: {self.quantity}\nDescription: {self.description}"


class DBCustomer(Base):
    __tablename__ = "customers"

    customer_id = Column(String(20), primary_key=True)   # jaise "C001"
    customer_name = Column(String(100), nullable=False)
    email = Column(String(100))
    phone = Column(String(20))
    address = Column(String(255))

    orders = relationship("DBOrder", back_populates="customer")

    def __str__(self):
        return f"Name: {self.customer_name}\nEmail: {self.email}\nPhone: {self.phone}\nAddress: {self.address}"


class DBOrder(Base):
    __tablename__ = "orders"

    order_id = Column(String(20), primary_key=True)   # jaise "O9"
    customer_id = Column(String(20), ForeignKey("customers.customer_id"))
    discount = Column(Float, default=0)

    customer = relationship("DBCustomer", back_populates="orders")
    items = relationship("DBOrderItem", back_populates="order")

    def calculate_subtotal(self):
        subtotal = 0
        for item in self.items:
            subtotal += item.get_item_total()
        return subtotal

    def calculate_total(self):
        return self.calculate_subtotal() - self.discount


class DBOrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)   # yahan naya auto ID theek hai, kyunki original data mein item ki apni ID nahi thi
    order_id = Column(String(20), ForeignKey("orders.order_id"))
    product_id = Column(String(20), ForeignKey("products.product_id"))
    quantity = Column(Integer, nullable=False)
    customization = Column(String(255), nullable=True)

    order = relationship("DBOrder", back_populates="items")
    product = relationship("DBProduct", back_populates="order_items")

    def get_item_total(self):
        return self.product.price * self.quantity