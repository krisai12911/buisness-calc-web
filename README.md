# SK Bill - Business Billing System

A complete billing application with Python FastAPI backend and JavaScript frontend.

## Features

- **Frontend**: Standalone HTML/CSS/JS billing interface
- **Backend**: FastAPI with SQLAlchemy for data persistence
- **Product Management**: Products with multiple packages (different weights)
- **Quality Levels**: Standard, Premium, Deluxe with price multipliers
- **Bill Generation**: Complete invoicing with tax calculations
- **Local Storage**: Frontend saves data locally
- **API Integration**: Backend provides RESTful API

## Quick Start

### Backend Setup

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the backend server:**
   ```bash
   python run.py
   ```

3. **Access the API:**
   - API Documentation: http://localhost:8000/docs
   - Base URL: http://localhost:8000

### Frontend Usage

1. **Open the frontend:**
   - Simply open `index.html` in your browser
   - No server required for frontend

2. **Use the billing interface:**
   - Select products, packages, and quality levels
   - Add items with quantities
   - Apply discounts
   - Print or save as PDF

## API Endpoints

### Products
- `GET /products` - Get all products with packages
- `GET /products/{product_id}/packages` - Get packages for a product

### Bills
- `POST /bills` - Create a new bill
- `GET /bills` - Get all bills (paginated)
- `GET /bills/{bill_id}` - Get a specific bill
- `PUT /bills/{bill_id}` - Update a bill
- `DELETE /bills/{bill_id}` - Delete a bill

### Bill Items
- `POST /bills/{bill_id}/items` - Add item to bill
- `PUT /bills/{bill_id}/items/{item_id}` - Update bill item
- `DELETE /bills/{bill_id}/items/{item_id}` - Delete bill item

## Database

The application uses SQLite by default (can be changed to PostgreSQL/MySQL).

### Models
- **Product**: Products with SKU and default tax
- **Package**: Different package sizes (weights) for products
- **Quality**: Quality levels with price multipliers
- **Bill**: Complete bill information
- **BillItem**: Individual items in a bill

## Sample Data

The system comes with pre-loaded products:
- Tea (100g, 250g, 500g, 1kg)
- Sugar (500g, 1kg, 5kg)
- Rice (1kg, 5kg, 10kg)
- Coffee (100g, 250g, 500g)
- Spices (50g, 100g, 250g)

Quality levels:
- Standard (1.0x multiplier)
- Premium (1.15x multiplier)
- Deluxe (1.3x multiplier)

## Development

### Backend Development
```bash
# Install dependencies
pip install -r requirements.txt

# Run with auto-reload
uvicorn main:app --reload

# Create new migration (if using Alembic)
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

### Frontend Development
- Edit `index.html`, `styles.css`, `app.js`
- No build process required
- Uses vanilla JavaScript with modern ES6+ features

## Configuration

### Environment Variables
- `DATABASE_URL`: Database connection string (default: SQLite)

### CORS Settings
Currently configured to allow all origins. For production, update CORS settings in `main.py`.

## File Structure

```
skbill/
├── index.html          # Frontend interface
├── styles.css          # Frontend styles
├── app.js             # Frontend logic
├── main.py            # FastAPI application
├── database.py        # Database configuration
├── models.py          # SQLAlchemy models
├── schemas.py         # Pydantic schemas
├── crud.py           # Database operations
├── seed_data.py      # Initial data creation
├── run.py            # Server runner
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

## License

MIT License - feel free to use and modify as needed.
