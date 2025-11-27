from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, Product, Package

def create_initial_data():
    """Create initial products, packages, and quality levels"""
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Check if data already exists
        if db.query(Product).first():
            print("Data already exists, skipping seed...")
            return
        
        
        # Create products and packages
        products_data = [
            {
                "id": "peanut",
                "name": "Peanut",
                "sku": "PNT",
                "default_tax": 5.0,
                "packages": [
                    {"id": "pnt-100", "label": "100 g", "grams": 100, "base_price": 15},
                    {"id": "pnt-250", "label": "250 g", "grams": 250, "base_price": 40},
                    {"id": "pnt-500", "label": "500 g", "grams": 500, "base_price": 75},
                    {"id": "pnt-1000", "label": "1 kg", "grams": 1000, "base_price": 150},
                ]
            },
            {
                "id": "chana",
                "name": "Chana",
                "sku": "CHN",
                "default_tax": 5.0,
                "packages": [
                    {"id": "chn-250", "label": "250 g", "grams": 250, "base_price": 40},
                    {"id": "chn-500", "label": "500 g", "grams": 500, "base_price": 60},
                    {"id": "chn-1000", "label": "1 kg", "grams": 1000, "base_price": 120},
                    {"id": "chn-5000", "label": "5 kg", "grams": 5000, "base_price": 600},
                ]
            },
            {
                "id": "farsan",
                "name": "Farsan",
                "sku": "FRS",
                "default_tax": 0.0,
                "packages": [
                    {"id": "frs-250", "label": "250 g", "grams": 250, "base_price": 40},
                    {"id": "frs-500", "label": "500 g", "grams": 500, "base_price": 80},
                    {"id": "frs-1000", "label": "1 kg", "grams": 1000, "base_price": 160},
                ]
            },
            {
                "id": "coffee",
                "name": "Coffee",
                "sku": "COF",
                "default_tax": 5.0,
                "packages": [
                    {"id": "cof-100", "label": "100 g", "grams": 100, "base_price": 120},
                    {"id": "cof-250", "label": "250 g", "grams": 250, "base_price": 280},
                    {"id": "cof-500", "label": "500 g", "grams": 500, "base_price": 520},
                ]
            },
            {
                "id": "spices",
                "name": "Spices Mix",
                "sku": "SPI",
                "default_tax": 5.0,
                "packages": [
                    {"id": "spi-50", "label": "50 g", "grams": 50, "base_price": 80},
                    {"id": "spi-100", "label": "100 g", "grams": 100, "base_price": 150},
                    {"id": "spi-250", "label": "250 g", "grams": 250, "base_price": 350},
                ]
            }
        ]
        
        for product_data in products_data:
            # Create product
            product = Product(
                id=product_data["id"],
                name=product_data["name"],
                sku=product_data["sku"],
                default_tax=product_data["default_tax"]
            )
            db.add(product)
            db.flush()  # Get the product ID
            
            # Create packages for this product
            for package_data in product_data["packages"]:
                package = Package(
                    id=package_data["id"],
                    product_id=product.id,
                    label=package_data["label"],
                    grams=package_data["grams"],
                    base_price=package_data["base_price"]
                )
                db.add(package)
        
        db.commit()
        print("✅ Initial data created successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating initial data: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    create_initial_data()
