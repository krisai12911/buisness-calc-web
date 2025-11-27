from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import uvicorn

from database import get_db, engine
from models import Base
from schemas import (
    BillCreate, BillResponse, BillUpdate,
    ProductResponse, PackageResponse,
    BillItemCreate, BillItemResponse,
    CustomerCreate, CustomerResponse
)
from crud import (
    create_bill, get_bill, get_bills, update_bill, delete_bill,
    get_products, get_packages_by_product,
    create_bill_item, update_bill_item, delete_bill_item,
    get_analytics_data, get_product_sales,
    create_customer, get_customer_by_phone, get_customers, search_customers
)

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="SK Bill API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "SK Bill API is running"}

# Product endpoints
# Customer endpoints
@app.post("/customers", response_model=CustomerResponse)
async def create_customer_endpoint(customer: CustomerCreate, db: Session = Depends(get_db)):
    """Create a new customer"""
    # Check if customer with same phone already exists
    existing = get_customer_by_phone(db, customer.phone)
    if existing:
        raise HTTPException(status_code=400, detail="Customer with this phone number already exists")
    return create_customer(db=db, customer=customer)

@app.get("/customers", response_model=List[CustomerResponse])
async def read_customers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all customers"""
    return get_customers(db, skip=skip, limit=limit)

@app.get("/customers/search")
async def search_customers_endpoint(q: str, db: Session = Depends(get_db)):
    """Search customers by name or phone"""
    customers = search_customers(db, q)
    return customers

@app.get("/customers/phone/{phone}", response_model=CustomerResponse)
async def get_customer_by_phone_endpoint(phone: str, db: Session = Depends(get_db)):
    """Get customer by phone number"""
    customer = get_customer_by_phone(db, phone)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

# Product endpoints
@app.get("/products", response_model=List[ProductResponse])
async def read_products(db: Session = Depends(get_db)):
    """Get all products with their packages"""
    return get_products(db)

@app.get("/products/{product_id}/packages", response_model=List[PackageResponse])
async def read_packages(product_id: str, db: Session = Depends(get_db)):
    """Get packages for a specific product"""
    packages = get_packages_by_product(db, product_id)
    if not packages:
        raise HTTPException(status_code=404, detail="Product not found")
    return packages

# Bill endpoints
@app.post("/bills", response_model=BillResponse)
async def create_bill_endpoint(bill: BillCreate, db: Session = Depends(get_db)):
    """Create a new bill"""
    return create_bill(db=db, bill=bill)

@app.get("/bills", response_model=List[BillResponse])
async def read_bills(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all bills with pagination"""
    bills = get_bills(db, skip=skip, limit=limit)
    return bills

@app.get("/bills/summary")
async def read_bills_summary(db: Session = Depends(get_db)):
    """Get simplified bill summary for history view"""
    bills = get_bills(db, skip=0, limit=1000)  # Get all bills for now
    
    summary = []
    for bill in bills:
        item_count = len(bill.items) if bill.items else 0
        item_names = []
        if bill.items:
            item_names = [item.description or f"Item {i+1}" for i, item in enumerate(bill.items[:3])]
            if len(bill.items) > 3:
                item_names.append(f"... and {len(bill.items) - 3} more")
        
        summary.append({
            "id": bill.id,
            "bill_number": bill.bill_number,
            "bill_date": bill.bill_date,
            "customer_name": bill.customer_name,
            "item_count": item_count,
            "item_summary": ", ".join(item_names) if item_names else "No items",
            "grand_total": bill.grand_total
        })
    
    return summary

@app.get("/bills/{bill_id}", response_model=BillResponse)
async def read_bill(bill_id: int, db: Session = Depends(get_db)):
    """Get a specific bill by ID"""
    bill = get_bill(db, bill_id=bill_id)
    if bill is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    return bill

@app.put("/bills/{bill_id}", response_model=BillResponse)
async def update_bill_endpoint(bill_id: int, bill: BillUpdate, db: Session = Depends(get_db)):
    """Update a bill"""
    db_bill = get_bill(db, bill_id=bill_id)
    if db_bill is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    return update_bill(db=db, db_bill=db_bill, bill=bill)

@app.delete("/bills/{bill_id}")
async def delete_bill_endpoint(bill_id: int, db: Session = Depends(get_db)):
    """Delete a bill"""
    db_bill = get_bill(db, bill_id=bill_id)
    if db_bill is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    delete_bill(db, bill_id=bill_id)
    return {"message": "Bill deleted successfully"}

# Bill item endpoints
@app.post("/bills/{bill_id}/items", response_model=BillItemResponse)
async def create_bill_item_endpoint(bill_id: int, item: BillItemCreate, db: Session = Depends(get_db)):
    """Add an item to a bill"""
    db_bill = get_bill(db, bill_id=bill_id)
    if db_bill is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    return create_bill_item(db=db, item=item, bill_id=bill_id)

@app.put("/bills/{bill_id}/items/{item_id}", response_model=BillItemResponse)
async def update_bill_item_endpoint(bill_id: int, item_id: int, item: BillItemCreate, db: Session = Depends(get_db)):
    """Update a bill item"""
    db_bill = get_bill(db, bill_id=bill_id)
    if db_bill is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    
    db_item = next((i for i in db_bill.items if i.id == item_id), None)
    if db_item is None:
        raise HTTPException(status_code=404, detail="Bill item not found")
    
    return update_bill_item(db=db, db_item=db_item, item=item)

@app.delete("/bills/{bill_id}/items/{item_id}")
async def delete_bill_item_endpoint(bill_id: int, item_id: int, db: Session = Depends(get_db)):
    """Delete a bill item"""
    db_bill = get_bill(db, bill_id=bill_id)
    if db_bill is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    
    db_item = next((i for i in db_bill.items if i.id == item_id), None)
    if db_item is None:
        raise HTTPException(status_code=404, detail="Bill item not found")
    
    delete_bill_item(db, item_id=item_id)
    return {"message": "Bill item deleted successfully"}

# Analytics endpoints
@app.get("/analytics/summary")
async def get_analytics_summary(period: str = "day", db: Session = Depends(get_db)):
    """Get collection summary for day/week/month"""
    analytics = get_analytics_data(db, period)
    return analytics

@app.get("/analytics/products")
async def get_product_analytics(period: str = "day", db: Session = Depends(get_db)):
    """Get product-wise sales for day/week/month"""
    product_sales = get_product_sales(db, period)
    return product_sales

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
