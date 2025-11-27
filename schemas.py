from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# Customer schemas
class CustomerBase(BaseModel):
    name: str
    phone: str
    email: Optional[str] = None
    address: Optional[str] = None
    customer_type: str = "regular"
    discount_percentage: float = 0.0
    notes: Optional[str] = None

class CustomerCreate(CustomerBase):
    pass

class CustomerResponse(CustomerBase):
    id: int
    total_purchases: float
    last_purchase_date: Optional[datetime] = None
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Package schemas
class PackageBase(BaseModel):
    label: str
    grams: int
    base_price: float

class PackageCreate(PackageBase):
    product_id: str

class PackageResponse(PackageBase):
    id: str
    product_id: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Product schemas
class ProductBase(BaseModel):
    name: str
    sku: str
    default_tax: float = 0.0

class ProductCreate(ProductBase):
    pass

class ProductResponse(ProductBase):
    id: str
    is_active: bool
    created_at: datetime
    packages: List[PackageResponse] = []
    
    class Config:
        from_attributes = True

# Bill Item schemas
class BillItemBase(BaseModel):
    product_id: Optional[str] = None
    package_id: Optional[str] = None
    description: Optional[str] = None
    sku: Optional[str] = None
    quantity: float = 1.0
    unit_price: float = 0.0
    tax_rate: float = 0.0

class BillItemCreate(BillItemBase):
    pass

class BillItemResponse(BillItemBase):
    id: int
    bill_id: int
    total_price: float
    tax_amount: float
    line_total: float
    created_at: datetime
    product: Optional[ProductResponse] = None
    package: Optional[PackageResponse] = None
    
    class Config:
        from_attributes = True

# Bill schemas
class BillBase(BaseModel):
    bill_number: Optional[str] = None
    business_name: Optional[str] = None
    business_address: Optional[str] = None
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_address: Optional[str] = None
    notes: Optional[str] = None
    discount_amount: float = 0.0
    discount_type: str = "flat"

class BillCreate(BillBase):
    items: List[BillItemCreate] = []

class BillUpdate(BillBase):
    items: Optional[List[BillItemCreate]] = None

class BillResponse(BillBase):
    id: int
    bill_date: datetime
    subtotal: float
    tax_total: float
    grand_total: float
    created_at: datetime
    updated_at: Optional[datetime] = None
    items: List[BillItemResponse] = []
    
    class Config:
        from_attributes = True
