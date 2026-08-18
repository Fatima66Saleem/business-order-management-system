# Business Order Management System

A Python command-line application for a small business (Uzfa Creations) that sells customized bouquets (flower, ribbon, snack, money, jewellery), resin art (keychains), and hardboard school projects. The system manages products, customers, and orders, including data cleaning, business logic, order history, and external API integrations.

## Features

- Load product and customer data from JSON files
- Clean and validate messy data (whitespace, capitalization, invalid prices/quantities, duplicates)
- Search products by name or category
- View out-of-stock and low-stock products
- View total inventory value and product counts by category
- Create customer orders with quantity and stock validation
- Optional item customization (e.g. a specific letter for a keychain, a message for a bouquet)
- Automatically register new customers with system-generated unique IDs
- Verify a new customer's city using a live location API
- View any product's price converted to USD using a live exchange rate
- Save every completed order to a persistent order history file, viewable from the menu
- Handles invalid input, missing files, and API failures without crashing

## Requirements

- Python 3.10+
- Install dependencies:

pip install -r requirements.txt


## How to Run

python main.py

The application starts a menu-driven command-line interface:


```
=============================================
     BUSINESS ORDER MANAGEMENT SYSTEM
=============================================
 1. View all products
 2. Search product by name
 3. Search product by category
 4. View out-of-stock products
 5. View total inventory value
 6. Create new order
 7. View low-stock products
 8. View product counts by category
 9. View product price in USD
10. View order history
11. Search products by price range
12. Exit
=============================================
```


Enter the number of the option you want and follow the prompts. For example, choosing **6** walks you through finding or registering a customer, selecting products by ID, entering quantities, and optionally adding a customization note for each item then prints an order summary and saves it to order history.

## Project Structure

```text
business-order-management-system/
├── models/
│   ├── product.py           # Product, PerishableProduct, DurableProduct classes
│   ├── customer.py          # Customer class
│   ├── order.py             # Order class
│   └── order_item.py        # OrderItem class
├── services/
│   └── business_logic.py    # Search, filters, inventory summaries, lookups
├── utils/
│   ├── data_handler.py      # File loading/saving (with exception handling)
│   └── data_cleaner.py      # Data cleaning and validation functions
├── api/
│   └── external_api.py      # Exchange rate API and city verification API
├── data/
│   ├── products.json        # Raw sample product data (unmodified)
│   ├── customers.json       # Raw sample customer data (unmodified)
│   ├── cleaned_products.json # Cleaned output (auto-generated)
│   ├── cleaned_customers.json# Cleaned output (auto-generated)
│   └── orders.json          # Order history (auto-generated)
├── main.py                  # Application entry point (CLI)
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

The sample data intentionally includes imperfect records (extra whitespace, inconsistent capitalization, invalid/missing prices, negative quantities, and duplicate entries) to demonstrate the data cleaning logic. Cleaned data is written to separate output files (`cleaned_products.json`, `cleaned_customers.json`) so the original raw files are never modified.

## External APIs

This application integrates with **two** external APIs, each used for a different, meaningful purpose.

**1. Exchange Rate API** ([ExchangeRate-API](https://www.exchangerate-api.com/))
Fetches the live USD-to-PKR rate. Used from the menu (option 9) to show any product's price converted to USD — useful for overseas customers (e.g. Pakistanis abroad ordering gifts for family in Pakistan) who want to understand pricing in their own currency. Only the `PKR` field is extracted from the response; the rest is discarded.

**2. Location/Geocoding API** ([Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api))
Used during new customer registration to verify the city the customer entered. If the city is recognized, its name and country are confirmed back to the user. If not recognized, the address is still saved as entered — the app never blocks registration just because the city couldn't be verified. Only the name, country, and coordinates are extracted from the response.

**Failure handling (both APIs):** If a request fails (no internet, timeout, server error) or returns an unexpected structure, the application catches the exception, shows a clear message, and continues running instead of crashing.

## Key Technical Decisions

- **Dictionaries over objects for runtime data:** Product and customer data loaded from JSON is kept as dictionaries rather than converted into class instances everywhere, since the data is mostly read/searched/filtered rather than needing complex behavior at runtime. The `Order` and `OrderItem` classes still model real objects because they represent actual business entities being created during the session.
- **Composition over inheritance for Order-Customer:** An `Order` contains a `Customer`, but is not a type of `Customer` — this is a "has-a" relationship, so composition was used instead of inheritance.
- **Invalid prices default to 0, invalid quantities default to 0:** Rather than crashing on bad data, cleaning functions use `try/except` and fall back to a safe default. Products with a price of 0 are blocked from being ordered until corrected.
- **Auto-generated customer IDs:** New customers are never asked to type their own ID, to avoid accidental duplicate IDs colliding with existing records.
- **Cleaned files are the source of truth after first run:** On startup, the app checks if a cleaned output file already exists and loads from that instead of re-processing the raw file, so newly added customers/products persist across sessions.
- **Low stock vs out of stock kept separate:** Out of stock means quantity is exactly 0; low stock means quantity is above 0 but at or below a threshold (default 5). A product only appears in one category, not both.
- **Order history is append-only:** Every completed order is converted to a dictionary (`Order.to_dict()`) and appended to `data/orders.json`, so the business owner has a permanent record of what was ordered, by whom, and when — without ever overwriting previous orders.
- **Optional item customization:** `OrderItem` accepts an optional `customization` field (defaults to `None`), used for things like a specific letter on a keychain or a message on a bouquet. This is generic across all products rather than hard-coded to one category.
- **Inheritance example (not used in the live flow):** `PerishableProduct` and `DurableProduct` (in `models/product.py`) demonstrate inheritance and polymorphism for bouquets (perishable) vs resin/hardboard items (durable). They aren't wired into the current dictionary-based flow, but represent how the design would extend if the app became fully object-oriented.
- **Static and class methods on Product:** `calculate_discounted_price` (static) and `from_dict` (class method) are included to demonstrate these concepts as required by the assignment. They aren't called in the current dictionary-based flow, but represent, respectively, a standalone discount calculation and how raw JSON records would convert into full `Product` objects if the app were fully object-oriented.