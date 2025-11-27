from sqlalchemy.orm import Session
from sqlalchemy import and_, func, desc
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timedelta

from models import Bill, BillItem, Product, Package, Customer
from schemas import BillCreate, BillUpdate, BillItemCreate, CustomerCreate

# Customer CRUD
def create_customer(db: Session, customer: CustomerCreate) -> Customer:
    """Create a new customer"""
    db_customer = Customer(**customer.dict())
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer

def get_customer_by_phone(db: Session, phone: str) -> Optional[Customer]:
    """Get customer by phone number"""
    return db.query(Customer).filter(Customer.phone == phone).first()

def get_customers(db: Session, skip: int = 0, limit: int = 100) -> List[Customer]:
    """Get all customers"""
    return db.query(Customer).filter(Customer.is_active == True).offset(skip).limit(limit).all()

def search_customers(db: Session, search_term: str) -> List[Customer]:
    """Search customers by name or phone"""
    return db.query(Customer).filter(
        and_(
            Customer.is_active == True,
            (Customer.name.ilike(f"%{search_term}%") | Customer.phone.ilike(f"%{search_term}%"))
        )
    ).all()

# Product CRUD
def get_products(db: Session) -> List[Product]:
    """Get all active products with their packages"""
    return db.query(Product).filter(Product.is_active == True).all()

def get_packages_by_product(db: Session, product_id: str) -> List[Package]:
    """Get all active packages for a product"""
    return db.query(Package).filter(
        and_(Package.product_id == product_id, Package.is_active == True)
    ).all()


# Bill CRUD
def create_bill(db: Session, bill: BillCreate) -> Bill:
    """Create a new bill with items"""
    # Generate bill number if not provided
    if not bill.bill_number:
        bill.bill_number = f"INV-{uuid.uuid4().hex[:8].upper()}"
    
    db_bill = Bill(
        bill_number=bill.bill_number,
        business_name=bill.business_name,
        business_address=bill.business_address,
        customer_name=bill.customer_name,
        customer_phone=bill.customer_phone,
        customer_address=bill.customer_address,
        notes=bill.notes,
        discount_amount=bill.discount_amount,
        discount_type=bill.discount_type,
    )
    
    db.add(db_bill)
    db.flush()  # Get the bill ID
    
    # Add items
    for item_data in bill.items:
        create_bill_item(db, item_data, db_bill.id)
    
    # Calculate totals
    calculate_bill_totals(db, db_bill)
    
    db.commit()
    db.refresh(db_bill)
    return db_bill

def get_bill(db: Session, bill_id: int) -> Optional[Bill]:
    """Get a bill by ID"""
    return db.query(Bill).filter(Bill.id == bill_id).first()

def get_bills(db: Session, skip: int = 0, limit: int = 100) -> List[Bill]:
    """Get all bills with pagination"""
    return db.query(Bill).offset(skip).limit(limit).all()

def update_bill(db: Session, db_bill: Bill, bill: BillUpdate) -> Bill:
    """Update a bill"""
    for field, value in bill.dict(exclude_unset=True, exclude={"items"}).items():
        setattr(db_bill, field, value)
    
    # Update items if provided
    if bill.items is not None:
        # Remove existing items
        for item in db_bill.items:
            db.delete(item)
        
        # Add new items
        for item_data in bill.items:
            create_bill_item(db, item_data, db_bill.id)
    
    # Recalculate totals
    calculate_bill_totals(db, db_bill)
    
    db.commit()
    db.refresh(db_bill)
    return db_bill

def delete_bill(db: Session, bill_id: int):
    """Delete a bill"""
    db_bill = get_bill(db, bill_id)
    if db_bill:
        db.delete(db_bill)
        db.commit()

# Bill Item CRUD
def create_bill_item(db: Session, item: BillItemCreate, bill_id: int) -> BillItem:
    """Create a new bill item"""
    # Get package base price if package_id is provided
    unit_price = item.unit_price
    if item.package_id:
        package = db.query(Package).filter(Package.id == item.package_id).first()
        if package:
            unit_price = package.base_price
    
    # Calculate totals
    total_price = unit_price * item.quantity
    tax_amount = (total_price * item.tax_rate) / 100
    line_total = total_price + tax_amount
    
    db_item = BillItem(
        bill_id=bill_id,
        product_id=item.product_id,
        package_id=item.package_id,
        description=item.description,
        sku=item.sku,
        quantity=item.quantity,
        unit_price=unit_price,
        total_price=total_price,
        tax_rate=item.tax_rate,
        tax_amount=tax_amount,
        line_total=line_total,
    )
    
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

def update_bill_item(db: Session, db_item: BillItem, item: BillItemCreate) -> BillItem:
    """Update a bill item"""
    # Get package base price if package_id is provided
    unit_price = item.unit_price
    if item.package_id:
        package = db.query(Package).filter(Package.id == item.package_id).first()
        if package:
            unit_price = package.base_price
    
    # Calculate totals
    total_price = unit_price * item.quantity
    tax_amount = (total_price * item.tax_rate) / 100
    line_total = total_price + tax_amount
    
    # Update fields
    for field, value in item.dict(exclude_unset=True).items():
        setattr(db_item, field, value)
    
    db_item.unit_price = unit_price
    db_item.total_price = total_price
    db_item.tax_amount = tax_amount
    db_item.line_total = line_total
    
    db.commit()
    db.refresh(db_item)
    return db_item

def delete_bill_item(db: Session, item_id: int):
    """Delete a bill item"""
    db_item = db.query(BillItem).filter(BillItem.id == item_id).first()
    if db_item:
        db.delete(db_item)
        db.commit()

def calculate_bill_totals(db: Session, bill: Bill):
    """Calculate and update bill totals"""
    subtotal = sum(item.total_price for item in bill.items)
    tax_total = sum(item.tax_amount for item in bill.items)
    
    # Apply discount
    discount_amount = bill.discount_amount
    if bill.discount_type == "percent":
        discount_amount = (subtotal * bill.discount_amount) / 100
    
    taxable_base = max(0, subtotal - discount_amount)
    grand_total = taxable_base + tax_total
    
    bill.subtotal = subtotal
    bill.tax_total = tax_total
    bill.discount_amount = discount_amount
    bill.grand_total = grand_total

# Analytics CRUD
def get_analytics_data(db: Session, period: str = "day") -> Dict[str, Any]:
    """Get collection analytics for specified period"""
    now = datetime.now()
    
    if period == "day":
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = now
    elif period == "week":
        start_date = now - timedelta(days=7)
        end_date = now
    elif period == "month":
        start_date = now - timedelta(days=30)
        end_date = now
    else:
        # Default to today
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = now
    
    # Get bills in the period
    bills = db.query(Bill).filter(
        Bill.bill_date >= start_date,
        Bill.bill_date <= end_date
    ).all()
    
    total_collection = sum(bill.grand_total for bill in bills)
    total_bills = len(bills)
    total_items = sum(len(bill.items) for bill in bills)
    total_tax = sum(bill.tax_total for bill in bills)
    total_discount = sum(bill.discount_amount for bill in bills)
    
    # Calculate average bill amount
    avg_bill_amount = total_collection / total_bills if total_bills > 0 else 0
    
    return {
        "period": period,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "total_collection": total_collection,
        "total_bills": total_bills,
        "total_items": total_items,
        "total_tax": total_tax,
        "total_discount": total_discount,
        "average_bill_amount": avg_bill_amount
    }

def get_product_sales(db: Session, period: str = "day") -> List[Dict[str, Any]]:
    """Get product-wise sales for specified period"""
    now = datetime.now()
    
    if period == "day":
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = now
    elif period == "week":
        start_date = now - timedelta(days=7)
        end_date = now
    elif period == "month":
        start_date = now - timedelta(days=30)
        end_date = now
    else:
        # Default to today
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = now
    
    # Get bill items in the period with product information
    query = db.query(
        Product.name.label('product_name'),
        Product.sku.label('product_sku'),
        Package.label.label('package_label'),
        func.sum(BillItem.quantity).label('total_quantity'),
        func.sum(BillItem.total_price).label('total_amount'),
        func.count(BillItem.id).label('order_count')
    ).join(
        BillItem, BillItem.product_id == Product.id
    ).outerjoin(
        Package, BillItem.package_id == Package.id
    ).join(
        Bill, BillItem.bill_id == Bill.id
    ).filter(
        Bill.bill_date >= start_date,
        Bill.bill_date <= end_date
    ).group_by(
        Product.id, Product.name, Product.sku, Package.label
    ).order_by(
        desc(func.sum(BillItem.total_price))
    ).all()
    
    product_sales = []
    for row in query:
        product_sales.append({
            "product_name": row.product_name,
            "product_sku": row.product_sku,
            "package_label": row.package_label or "N/A",
            "total_quantity": float(row.total_quantity),
            "total_amount": float(row.total_amount),
            "order_count": row.order_count
        })
    
    return product_sales
