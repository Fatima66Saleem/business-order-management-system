from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from models.database import Base


class DBProduct(Base):
    __tablename__ = "products"

    product_id = Column(String(20), primary_key=True)   # e.g. "P001"
    name = Column(String(100), nullable=False)
    category = Column(String(50))
    price = Column(Float, nullable=False)
    quantity = Column(Integer, default=0)
    description = Column(Text)
    image_url = Column(String(255), nullable=True)

    order_items = relationship("DBOrderItem", back_populates="product")
    images = relationship("DBProductImage", back_populates="product", cascade="all, delete-orphan", order_by="DBProductImage.sort_order")

    @property
    def image_urls(self):
        urls = [image.image_url for image in self.images]
        if self.image_url and self.image_url not in urls:
            urls.insert(0, self.image_url)
        return urls

    @property
    def image_items(self):
        return [{"id": image.id, "image_url": image.image_url} for image in self.images]

    def is_available(self):
        return self.quantity > 0

    def get_total_value(self):
        return self.price * self.quantity

    def __str__(self):
        return f"Name: {self.name}\nCategory: {self.category}\nPrice: Rs. {self.price}\nQuantity: {self.quantity}\nDescription: {self.description}"


class DBCustomer(Base):
    __tablename__ = "customers"

    customer_id = Column(String(20), primary_key=True)   # e.g. "C001"
    customer_name = Column(String(100), nullable=False)
    email = Column(String(100))
    phone = Column(String(20))
    address = Column(String(255))
    delivery_address = Column(String(500), nullable=True)
    password_hash = Column(String(255), nullable=True)   # set for customers who signed up with a password
    email_verified = Column(Integer, default=0, nullable=False)

    orders = relationship("DBOrder", back_populates="customer")
    reviews = relationship("DBReview", back_populates="customer", cascade="all, delete-orphan")

    def __str__(self):
        return f"Name: {self.customer_name}\nEmail: {self.email}\nPhone: {self.phone}\nAddress: {self.address}"


class DBProductImage(Base):
    __tablename__ = "product_images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(String(20), ForeignKey("products.product_id"), nullable=False)
    image_url = Column(String(255), nullable=False)
    sort_order = Column(Integer, default=0, nullable=False)

    product = relationship("DBProduct", back_populates="images")


class DBOrder(Base):
    __tablename__ = "orders"

    order_id = Column(String(20), primary_key=True)   # e.g. "O9"
    customer_id = Column(String(20), ForeignKey("customers.customer_id"))
    discount = Column(Float, default=0)
    delivery_fee = Column(Float, default=0)
    status = Column(String(20), default="Pending")    # Pending / Processing / Delivered / Cancelled
    admin_note = Column(Text, nullable=True)
    customer_reply = Column(Text, nullable=True)
    source = Column(String(20), default="web")        # web (customer checkout) / manual (admin phone/WhatsApp order)
    created_at = Column(DateTime, server_default=func.now())

    customer = relationship("DBCustomer", back_populates="orders")
    items = relationship("DBOrderItem", back_populates="order", cascade="all, delete-orphan")

    def calculate_subtotal(self):
        subtotal = 0
        for item in self.items:
            subtotal += item.get_item_total()
        return subtotal

    def calculate_total(self):
        return self.calculate_subtotal() - self.discount


class DBReview(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(String(20), ForeignKey("customers.customer_id"), nullable=False)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    customer = relationship("DBCustomer", back_populates="reviews")


class DBEmailVerificationCode(Base):
    __tablename__ = "email_verification_codes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(100), nullable=False)
    purpose = Column(String(20), nullable=False)
    code_hash = Column(String(128), nullable=False)
    payload = Column(Text, nullable=True)
    expires_at = Column(DateTime, nullable=False)


class DBOrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)   # auto-generated, since original data had no item-level ID
    order_id = Column(String(20), ForeignKey("orders.order_id"))
    product_id = Column(String(20), ForeignKey("products.product_id"))
    quantity = Column(Integer, nullable=False)
    customization = Column(String(255), nullable=True)

    order = relationship("DBOrder", back_populates="items")
    product = relationship("DBProduct", back_populates="order_items")

    def get_item_total(self):
        return self.product.price * self.quantity