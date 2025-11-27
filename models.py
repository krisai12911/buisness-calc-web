from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    phone = Column(String, unique=True, index=True)
    email = Column(String)
    address = Column(Text)
    customer_type = Column(String, default="regular")  # regular, wholesale, vip
    discount_percentage = Column(Float, default=0.0)
    total_purchases = Column(Float, default=0.0)
    last_purchase_date = Column(DateTime(timezone=True))
    notes = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    bills = relationship("Bill", back_populates="customer")

class Product(Base):
    __tablename__ = "products"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    sku = Column(String, nullable=False, unique=True)
    default_tax = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    packages = relationship("Package", back_populates="product", cascade="all, delete-orphan")

class Package(Base):
    __tablename__ = "packages"
    
    id = Column(String, primary_key=True, index=True)
    product_id = Column(String, ForeignKey("products.id"), nullable=False)
    label = Column(String, nullable=False)  # e.g., "500g", "1kg"
    grams = Column(Integer, nullable=False)  # weight in grams
    base_price = Column(Float, nullable=False)  # base price before quality multiplier
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    product = relationship("Product", back_populates="packages")


class Bill(Base):
    __tablename__ = "bills"
    
    id = Column(Integer, primary_key=True, index=True)
    bill_number = Column(String, unique=True, index=True)
    bill_date = Column(DateTime(timezone=True), server_default=func.now())
    
    # Business info
    business_name = Column(String)
    business_address = Column(Text)
    
    # Customer info
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True)
    customer_name = Column(String)
    customer_phone = Column(String)
    customer_address = Column(Text)
    
    # Bill totals
    subtotal = Column(Float, default=0.0)
    tax_total = Column(Float, default=0.0)
    discount_amount = Column(Float, default=0.0)
    discount_type = Column(String, default="flat")  # "flat" or "percent"
    grand_total = Column(Float, default=0.0)
    
    notes = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    items = relationship("BillItem", back_populates="bill", cascade="all, delete-orphan")
    customer = relationship("Customer", back_populates="bills")

class BillItem(Base):
    __tablename__ = "bill_items"
    
    id = Column(Integer, primary_key=True, index=True)
    bill_id = Column(Integer, ForeignKey("bills.id"), nullable=False)
    
    # Product selection
    product_id = Column(String, ForeignKey("products.id"))
    package_id = Column(String, ForeignKey("packages.id"))
    
    # Item details
    description = Column(String)
    sku = Column(String)
    quantity = Column(Float, default=1.0)
    unit_price = Column(Float, default=0.0)  # price per unit
    total_price = Column(Float, default=0.0)  # unit_price * quantity
    tax_rate = Column(Float, default=0.0)
    tax_amount = Column(Float, default=0.0)
    line_total = Column(Float, default=0.0)  # total_price + tax_amount
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    bill = relationship("Bill", back_populates="items")
    product = relationship("Product")
    package = relationship("Package")
