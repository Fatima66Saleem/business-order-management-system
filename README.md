# Business Order Management System

A FastAPI web application for Uzfa Creations, a small business selling customized bouquets (flower, ribbon, snack, money, jewellery), resin art (keychains), and hardboard school projects. It includes a customer shop, admin dashboard, order management, customer reviews, product customization, external API integrations, and persistent MySQL storage.

## Features

- Import initial product and customer data from JSON/CSV files
- Clean and validate messy data (whitespace, capitalization, invalid prices/quantities, duplicates)
- Search products by name or category
- View out-of-stock and low-stock products
- View total inventory value and product counts by category
- Create customer orders with quantity and stock validation
- Optional item customization (e.g. a specific letter for a keychain, a message for a bouquet)
- Automatically register new customers with system-generated unique IDs
- Verify a new customer's city using a live location API
- View any product's price converted to USD using a live exchange rate
- Save every completed order to persistent MySQL order history, viewable from the admin dashboard
- Collect customer ratings and reviews, linked to registered customers
- Let customers customize colour, name/initials, message, and extra instructions for any product
- Let admins upload multiple product images, which are shown in the admin table and customer gallery
- Filter products by name, category, stock level, and price range
- Handles invalid input, missing files, and API failures without crashing
- **Persistent storage in a MySQL database**, with optional initial JSON data migrated through SQLAlchemy ORM models

## Requirements

- Python 3.10+
- MySQL Server 8.x (Community Edition) and MySQL Workbench
- Install dependencies:

```
pip install -r requirements.txt
```

## Database Setup (MySQL)

This project stores live application data in a MySQL database (`uzfa_creations_db`) via SQLAlchemy ORM. The JSON files are retained only as import data for the migration step.

### 1. Install MySQL

Install MySQL Community Server and MySQL Workbench from the [official MySQL downloads page](https://dev.mysql.com/downloads/installer/). During setup, set a root password and note it down.

### 2. Create the database

In MySQL Workbench, run:
```sql
CREATE DATABASE uzfa_creations_db;
```

### 3. Configure environment variables

Copy `.env.example` to a new file named `.env` in the project root, and fill in your MySQL root password:
```
DB_PASSWORD=your_mysql_password_here
```

The `.env` file is excluded from version control via `.gitignore` — never commit real credentials.

### 4. Create the database tables

```
python create_tables.py
```

This creates six tables (`products`, `product_images`, `customers`, `orders`, `order_items`, `reviews`) matching the SQLAlchemy models in `models/db_models.py`, with foreign key relationships (`product_images` → `products`, `orders` → `customers`, `order_items` → `orders`/`products`, `reviews` → `customers`).

For an existing database, run `python migrate_cols.py` once to add newly introduced columns such as product image paths.

### 5. Migrate initial data into MySQL

```
python migrate_data.py
```

This reads the initial cleaned product/customer files and existing order data, then inserts records into MySQL. Re-running the script is safe because existing records are merged rather than duplicated. After migration, the web application uses MySQL as its live source of truth.

## How to Run the Web App (Admin Panel + Customer Shop)

The project uses a FastAPI backend (`api_main.py`) with an admin dashboard and a customer-facing shop in `frontend/`. Complete steps 1–5 above (MySQL setup + `create_tables.py` + `migrate_data.py`) first, then:

```
uvicorn api_main:app --reload
```

Leave that running in a terminal — it's your backend server. Then open your browser to:

- **Customer shop:** http://127.0.0.1:8000/app/customer/
- **Admin dashboard:** http://127.0.0.1:8000/app/admin/

Both pages talk to the API at `http://127.0.0.1:8000`, so the server must be running for either page to load any data — if you open `frontend/index.html` directly as a file without starting `uvicorn` first, every request will fail. Interactive API docs are also available at http://127.0.0.1:8000/docs.

All web-app changes are saved in MySQL: admin product/customer edits, uploaded records, customer registrations, orders, stock deductions, order status changes, item customizations, and customer reviews. The browser only remembers the cart and the customer's convenience ID; the order and review records are stored in MySQL after submission.

Product images are stored as files in `uploads/products/`, while their paths are stored in the MySQL `products.image_url` column. Images can be uploaded while adding or editing a product and must be JPG, PNG, WEBP, or GIF files smaller than 5 MB. Run `python migrate_cols.py` once for an existing database before using image uploads.

## Project Structure

```text
business-order-management-system/
├── models/
│   ├── product.py           # Product, PerishableProduct, DurableProduct classes
│   ├── customer.py          # Customer class
│   ├── order.py             # Order class
│   ├── order_item.py        # OrderItem class
│   ├── database.py          # SQLAlchemy engine/session setup (MySQL connection)
│   └── db_models.py         # SQLAlchemy ORM models, including DBReview
├── services/
│   └── business_logic.py    # Search, filters, inventory summaries, lookups
├── utils/
│   ├── data_handler.py      # File loading/saving (with exception handling)
│   └── data_cleaner.py      # Data cleaning and validation functions
├── api/
│   ├── product_routes.py    # Product CRUD and inventory reports/filters
│   ├── customer_routes.py   # Customer CRUD
│   ├── order_routes.py      # Orders, stock, customization, and statuses
│   ├── review_routes.py     # Customer ratings and reviews
│   ├── admin_routes.py      # CSV/JSON imports
│   └── external_api.py      # Exchange rate and city verification helpers
├── schemas/
│   ├── product_schema.py
│   ├── customer_schema.py
│   ├── order_schema.py
│   ├── review_schema.py
│   └── upload_schema.py
├── frontend/
│   ├── customer/            # Shop, contact, about, and dedicated reviews pages
│   └── admin/               # Admin dashboard and management tools
├── data/
│   ├── products.json         # Raw sample product data (unmodified)
│   ├── customers.json        # Raw sample customer data (unmodified)
│   ├── cleaned_products.json # Cleaned output (auto-generated)
│   ├── cleaned_customers.json# Cleaned output (auto-generated)
│   └── orders.json           # Order history (auto-generated)
├── create_tables.py         # Creates MySQL tables from the SQLAlchemy models
├── migrate_data.py          # Optional initial JSON-to-MySQL migration
├── .env.example              # Template for required environment variables
├── requirements.txt
├── AI_USAGE.md
└── README.md
```

## Data File Format

**Product record:**
```json
{
  "product_id": "P001",
  "name": "Rose Bouquet",
  "category": "Flower Bouquet",
  "price": 1200,
  "quantity": 8,
  "description": "Fresh rose bouquet arrangement"
}
```

**Customer record:**
```json
{
  "customer_id": "C001",
  "customer_name": "Ali Khan",
  "email": "ali.khan@gmail.com",
  "phone": "03001234567",
  "address": "Lahore"
}
```

The sample data intentionally includes imperfect records (extra whitespace, inconsistent capitalization, invalid/missing prices, negative quantities, and duplicate entries) to demonstrate the data cleaning logic. Cleaned data is written to separate output files so the original raw files are never modified. These files are optional import sources; live web-app changes are stored in MySQL.

## External APIs

This application integrates with **two** external APIs, each used for a different, meaningful purpose.

**1. Exchange Rate API** ([ExchangeRate-API](https://www.exchangerate-api.com/))
Fetches the live USD-to-PKR rate. Used in the customer shop to show product prices converted to USD — useful for overseas customers who want to understand pricing in their own currency. Only the `PKR` field is extracted from the response; the rest is discarded.

**2. Location/Geocoding API** ([Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api))
Used during new customer registration to verify the city the customer entered. If the city is recognized, its name and country are confirmed back to the user. If not recognized, the address is still saved as entered — the app never blocks registration just because the city couldn't be verified. Only the name, country, and coordinates are extracted from the response.

**Failure handling (both APIs):** If a request fails (no internet, timeout, server error) or returns an unexpected structure, the application catches the exception, shows a clear message, and continues running instead of crashing.

## Key Technical Decisions

- **SQLAlchemy ORM for live web data:** Products, customers, orders, order items, and reviews are represented by SQLAlchemy models and persisted in MySQL. JSON/CSV files are used only for optional initial imports.
- **Composition over inheritance for Order-Customer:** An `Order` contains a `Customer`, but is not a type of `Customer` — this is a "has-a" relationship, so composition was used instead of inheritance.
- **Invalid prices default to 0, invalid quantities default to 0:** Rather than crashing on bad data, cleaning functions use `try/except` and fall back to a safe default. Products with a price of 0 are blocked from being ordered until corrected.
- **Auto-generated customer IDs:** New customers are never asked to type their own ID, to avoid accidental duplicate IDs colliding with existing records.
- **MySQL is the source of truth for the web app:** Admin changes, registrations, orders, inventory, customizations, statuses, and reviews are written through the FastAPI API to MySQL. JSON files are used only for optional initial migration.
- **Low stock vs out of stock kept separate:** Out of stock means quantity is exactly 0; low stock means quantity is above 0 but at or below a threshold (default 5). A product only appears in one category, not both.
- **Order history is database-backed:** Every completed web order and its line items are committed to MySQL, including customer, quantity, customization, discount, stock changes, status, and timestamp.
- **Optional item customization:** `OrderItem` accepts an optional `customization` field, used for colour, initials, messages, sizing, packing, or other customer instructions. This is generic across all products rather than hard-coded to one category.
- **Customer-owned reviews:** Reviews are linked to an existing customer ID, validated by the API, stored in MySQL, and displayed in both the customer shop and admin dashboard.
- **Inheritance example (not used in the live flow):** `PerishableProduct` and `DurableProduct` (in `models/product.py`) demonstrate inheritance and polymorphism for bouquets (perishable) vs resin/hardboard items (durable). They aren't wired into the current dictionary-based flow, but represent how the design would extend if the app became fully object-oriented.
- **Static and class methods on Product:** `calculate_discounted_price` (static) and `from_dict` (class method) are included to demonstrate these concepts as required by the assignment. They aren't called in the current dictionary-based flow, but represent, respectively, a standalone discount calculation and how raw JSON records would convert into full `Product` objects if the app were fully object-oriented.
- **Business-meaningful primary keys in the database:** The SQLAlchemy models use the same string IDs as the JSON data (e.g. `P001`, `C001`, `O9`) as primary keys, instead of auto-incrementing integers, so the database stays consistent with the existing business ID scheme.
- **Credentials kept out of source code:** The MySQL password is loaded from a `.env` file via `python-dotenv` rather than hardcoded, and `.env` is excluded from version control — only `.env.example` (with a placeholder) is committed.