# Business Order Management System

A FastAPI web application for Uzfa Creations, a small business selling customized bouquets (flower, ribbon, snack, money, jewellery), resin art (keychains), and hardboard school projects. It includes a customer shop, protected admin dashboard, order and delivery management, email verification, customer reviews, product customization, AI assistance, external API integrations, and persistent MySQL storage.

## Customer Shop Demo

![Uzfa Creations customer shop](<img width="1857" height="843" alt="image" src="https://github.com/user-attachments/assets/8a04eab7-6354-48d7-ad6f-5bf8054fe34e" />
)

[Watch the project demo video on Google Drive](https://drive.google.com/file/d/1RlTuOmw7XfEvBfnfUDg7yMq_VPbNh9gT/view?usp=sharing)

## Features

- Import initial product and customer data from JSON/CSV files
- Clean and validate messy data (whitespace, capitalization, invalid prices/quantities, duplicates)
- Search products by name or category
- View out-of-stock and low-stock products
- View total inventory value and product counts by category
- Create customer orders with quantity and stock validation
- Optional item customization (e.g. a specific letter for a keychain, a message for a bouquet)
- Automatically register new customers with system-generated unique IDs
- Verify a new customer's delivery city using a live Pakistan-only geocoding API and collect their complete delivery address
- Calculate and persist delivery charges by verified Pakistan city
- View any product's price converted to USD using a live exchange rate
- Save every completed order to persistent MySQL order history, viewable from the admin dashboard
- Collect customer ratings and reviews, linked to registered customers
- Let customers customize colour, name/initials, message, and extra instructions for any product
- Route customized orders through a material-availability review before preparation, with customer updates, alternative approval, and email notification
- Let admins upload multiple product images, which are shown in the admin table and customer gallery
- Show each product's image in the customer cart and admin order view
- Let an admin add a new phone/WhatsApp customer inline while creating a manual order
- Let authenticated customers open My Orders, choose any order without remembering its ID, and view customer, delivery, item, and price details
- Filter products by name, category, stock level, and price range
- Handles invalid input, missing files, and API failures without crashing
- **Persistent storage in a MySQL database**, with optional initial JSON data migrated through SQLAlchemy ORM models
- **JWT-based authentication** for both admin and customers, with role-based access control on every write endpoint
- **Email OTP verification** for customer sign-up and password login, using an SMTP sender configured outside source control
- **MCP server** exposing every endpoint as a tool an agentic AI (Claude Desktop, etc.) can call directly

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

Copy `.env.example` to a new file named `.env` in the project root, and fill in the values:
```
DB_PASSWORD=your_mysql_password_here
ADMIN_USERNAME=admin
ADMIN_PASSWORD=change_this_to_a_strong_password
JWT_SECRET_KEY=replace_with_a_random_64_character_hex_string
GROQ_API_KEY=your_groq_api_key_here
# Optional; defaults to openai/gpt-oss-20b
# GROQ_MODEL=openai/gpt-oss-20b
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_sender_email@gmail.com
SMTP_PASSWORD=your_16_character_gmail_app_password
SMTP_FROM_EMAIL=your_sender_email@gmail.com
SMTP_USE_TLS=true
```

### Email verification setup

Customer sign-up and customer login use a six-digit email verification code. Configure an SMTP sender in `.env` before using this workflow:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_sender_email@gmail.com
SMTP_PASSWORD=your_16_character_gmail_app_password
SMTP_FROM_EMAIL=your_sender_email@gmail.com
SMTP_USE_TLS=true
```

For Gmail, enable two-step verification on the sender account and create a Google **App Password**. Put that app password in `SMTP_PASSWORD`; never use or share the normal Gmail password. Other SMTP providers can be used by replacing the host, port, credentials, and TLS setting with their values.

Generate a random `JWT_SECRET_KEY` with:
```
python -c "import secrets; print(secrets.token_hex(32))"
```

`ADMIN_USERNAME`/`ADMIN_PASSWORD`/`JWT_SECRET_KEY` all have local-dev fallbacks (`admin` / `admin123` / a fixed dev string) if left unset, so the app still runs out of the box — but **you must override all three before deploying anywhere public**, or anyone can log in as admin with the default password.

The `.env` file is excluded from version control via `.gitignore` — never commit real credentials.

### 4. Create the database tables

```
python create_tables.py
```

This creates seven tables (`products`, `product_images`, `customers`, `orders`, `order_items`, `reviews`, `email_verification_codes`) matching the SQLAlchemy models in `models/db_models.py`. Foreign key relationships include `product_images` → `products`, `orders` → `customers`, `order_items` → `orders`/`products`, and `reviews` → `customers`. The `orders` table includes status, source, discount, delivery fee, admin material-review note, and customer alternative-reply fields.

For an existing database, run `python migrate_cols.py` once to add newly introduced columns such as product image paths, order source, delivery fees, email verification state, and the email-verification-code table.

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

All web-app changes are saved in MySQL: admin product/customer edits, uploaded records, customer registrations, orders, stock deductions, order status and material-review updates, delivery fees, complete delivery addresses, item customizations, and customer reviews. The browser only remembers the cart plus the signed-in customer's convenience ID and delivery quote; the order and review records are stored in MySQL after submission.

Product images are stored as files in `uploads/products/`, while their paths are stored in the MySQL `products.image_url` column. Images can be uploaded while adding or editing a product and must be JPG, PNG, WEBP, or GIF files smaller than 5 MB. Run `python migrate_cols.py` once for an existing database before using image uploads.

## Authentication

Every write endpoint requires a valid JWT, obtained via `/auth/login` (admin) or `/auth/signup` / `/auth/login` (customer). Tokens are sent as `Authorization: Bearer <token>` and last 7 days.

- **Admin:** logs in with `ADMIN_USERNAME`/`ADMIN_PASSWORD` (from `.env`) at `/auth/login`. Can manage all products, customers, and orders, and can create orders/reviews on behalf of any customer (for phone/WhatsApp orders).
- **Customer:** registers at `/auth/signup` (password hashed with `bcrypt`) or logs in at `/auth/login` with their email/password. Can only place an order or post a review under their **own** `customer_id` — the API checks the token's identity against the request and returns `403` on any mismatch.
- **Email OTP verification:** A customer receives a six-digit code after sign-up and after each password login. `/auth/signup/verify` creates the account only after the code is correct; `/auth/login/verify` issues the JWT only after the code is correct. Codes are hashed in MySQL, expire after 10 minutes, and are invalidated when a replacement code is requested.
- **My Orders and tracking:** Logged-in customers use **My Orders** to see only their own order list and select an order without remembering an ID. `/orders/mine` and `/orders/{order_id}` enforce customer ownership; an admin can view all orders. This protects the customer contact details shown in tracking and provides the screen where customers approve a material alternative.
- **Delivery details:** A customer must provide both a verified Pakistan delivery city and a complete delivery address (house/flat, street, area, and optional landmark). The city determines delivery pricing; the detailed address is stored separately and shown to the customer and admin with the order.
- **Customer profile:** Logged-in customers can open My Profile from the account area to view and update their name, phone/WhatsApp number, verified delivery city, and complete delivery address. Saved changes are used for future orders and refresh the locally displayed delivery quote.
- **Password safety:** New passwords must use at least eight characters with uppercase, lowercase, number, and symbol. The signup and login inputs have a Show/Hide control for the value currently being typed, but an existing password is never displayed or emailed because only a bcrypt hash is stored.
- Both the admin dashboard and customer shop frontends are already wired to this: the admin panel gates every screen behind a login form, and the customer shop shows a "Log in" / "Hi, {name} · Log out" indicator in the nav and requires login before checkout or leaving a review.
- Passwords are hashed with `bcrypt` directly (not `passlib`, whose bcrypt version-detection breaks on modern `bcrypt` releases).

## Agentic AI Tools (MCP Server)

`mcp_server.py` exposes the same REST API as a set of **28 MCP tools** an agentic AI (Claude Desktop, etc.) can call directly — e.g. "show me low-stock products", "create an order for C001", "mark order O12 as Delivered". It calls the running FastAPI app rather than touching the database directly, so all business rules (stock checks, ownership checks, validation) stay in one place.

Run the API first, then in a separate terminal:
```
python mcp_server.py
```

Tool groups:
- **Auth:** `admin_login`
- **Products:** `list_products`, `get_product`, `get_product_summary`, `filter_products`, `create_product`, `update_product`, `delete_product`, `upload_product_image`, `upload_product_gallery`, `delete_gallery_image`, `bulk_upload_products`
- **Customers:** `list_customers`, `get_customer`, `create_customer`, `update_customer`, `delete_customer`, `lookup_customer_id`, `bulk_upload_customers`
- **Orders:** `list_orders`, `get_order`, `create_order`, `update_order_status`, `delete_order`
- **Reviews:** `list_reviews`, `create_review`

All admin-only tools require `admin_login` first, same as the admin dashboard. Image/CSV/JSON upload tools take a local file path and upload it to the API as multipart form data.

## In-Website AI Chat Assistant

Both the admin dashboard and the customer shop have a floating 💬 chat bubble (bottom-right) backed by **Groq's OpenAI-compatible function calling** (free, no credit card required). It's a second, separate way to reach the same underlying actions as the MCP tools above — this one lives inside the website itself, for people who don't have Claude Desktop.

- **Setup:** get a free key at https://console.groq.com/keys, set `GROQ_API_KEY` in `.env`, and restart the server. The default model is `openai/gpt-oss-20b`; override it with `GROQ_MODEL` only when selecting a model enabled for your Groq account. Without a key, the widget replies with a clear "AI assistant is unavailable" message instead of failing silently.
- **Admin chat:** full access — products, customers, orders, reviews, reports. Uses the admin's own logged-in session, so it can never do more than the admin dashboard already allows.
- **Customer chat:** the chat bubble is visible to visitors, but its input is enabled only for a **logged-in** customer. Once logged in, it is automatically scoped to that customer — it can browse the catalogue, check *their own* orders, place a new order, and post a review, but can never see or touch another customer's data (there's no `list_customers`/`list_orders`-style tool exposed to it at all).
- **Destructive actions** (`delete_product`, `delete_customer`, `delete_order` — admin only) require an explicit confirmation step: the assistant first describes what it's about to delete and waits for a yes/no click (rendered as buttons in the chat) before actually deleting anything. Everything else (create/update/place order/post review) runs immediately, since those are safe and reversible from the dashboard.
- **How it's wired:** `services/agent_tools.py` defines role-scoped Python methods that `services/openai_tool_schema.py` auto-converts (from their type hints/docstrings) into OpenAI-style tool schemas. Each method calls the same REST API over HTTP using the logged-in user's own JWT. `services/groq_agent.py` runs the actual tool-calling loop against Groq; `api/agent_routes.py` exposes it as `POST /agent/chat`. The chat itself is stateless server-side — the browser keeps the message history in memory and resends it each turn, so a page refresh starts a fresh conversation.
- **Switching providers later:** because Groq speaks the standard OpenAI tool-calling format, swapping to GitHub Models, OpenRouter, or OpenAI itself only means changing the `base_url`/`api_key`/model name in `services/groq_agent.py` — `agent_tools.py` and the schema builder don't need to change.

## Project Structure

```text
business-order-management-system/
├── models/
│   ├── database.py          # SQLAlchemy engine/session setup (MySQL connection)
│   └── db_models.py         # SQLAlchemy ORM models (Product, Customer, Order, OrderItem, Review, etc.)
├── utils/
│   ├── auth.py               # Password hashing (bcrypt) and JWT create/verify helpers
│   ├── data_cleaner.py       # Data cleaning and validation functions (for CSV/JSON bulk uploads)
│   ├── delivery.py           # Pakistan city verification and city-based delivery pricing
│   └── email_otp.py          # SMTP delivery and secure hashing of email verification codes
├── services/
│   ├── agent_tools.py         # Role-scoped tool functions for the AI chat assistant
│   ├── openai_tool_schema.py  # Converts those tool functions into OpenAI-style schemas
│   └── groq_agent.py          # Groq (OpenAI-compatible) function-calling loop for one chat turn
├── api/
│   ├── auth_routes.py        # Signup/login OTP, customer profile, and /auth/me
│   ├── agent_routes.py       # /agent/chat — the in-website AI assistant endpoint
│   ├── deps.py                # require_admin / get_current_user FastAPI dependencies
│   ├── product_routes.py    # Product CRUD, image/gallery uploads, inventory reports/filters
│   ├── customer_routes.py   # Customer CRUD, ID lookup
│   ├── order_routes.py      # Orders, stock, customization, and statuses
│   ├── review_routes.py     # Customer ratings and reviews
│   ├── admin_routes.py      # CSV/JSON bulk imports
│   └── external_api.py      # Exchange rate and city verification helpers
├── schemas/
│   ├── product_schema.py
│   ├── customer_schema.py
│   ├── order_schema.py
│   ├── review_schema.py
│   └── upload_schema.py
├── frontend/
│   ├── customer/            # Shop, contact, about, and dedicated reviews pages (with login/signup)
│   └── admin/               # Admin dashboard, gated behind a login screen
├── data/
│   ├── products.json         # Raw sample product data (unmodified)
│   ├── customers.json        # Raw sample customer data (unmodified)
│   ├── cleaned_products.json # Cleaned output (auto-generated)
│   ├── cleaned_customers.json# Cleaned output (auto-generated)
│   └── orders.json           # Order history (auto-generated)
├── create_tables.py         # Creates MySQL tables from the SQLAlchemy models
├── migrate_data.py          # Optional initial JSON-to-MySQL migration
├── mcp_server.py             # MCP server exposing the API as tools for an agentic AI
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
  "address": "Lahore",
  "delivery_address": "House 24, Street 6, Model Town, near Main Market"
}
```

The sample data intentionally includes imperfect records (extra whitespace, inconsistent capitalization, invalid/missing prices, negative quantities, and duplicate entries) to demonstrate the data cleaning logic. Cleaned data is written to separate output files so the original raw files are never modified. These files are optional import sources; live web-app changes are stored in MySQL.

## External APIs

This application integrates with **two** external APIs, each used for a different, meaningful purpose.

**1. Exchange Rate API** ([ExchangeRate-API](https://www.exchangerate-api.com/))
Fetches the live USD-to-PKR rate. Used in the customer shop to show product prices converted to USD — useful for overseas customers who want to understand pricing in their own currency. Only the `PKR` field is extracted from the response; the rest is discarded.

**2. Location/Geocoding API** ([Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api))
Used during customer registration and manual customer entry to verify the delivery city. Requests are constrained to Pakistan (`countryCode=PK`), and the backend independently validates the selected city before saving it. A non-Pakistan or unrecognized location is rejected. Customers must also provide a complete delivery address with house/flat number, street, area, and an optional nearby landmark; this is stored separately from the verified city. Named delivery fees are Rs. 250 for Karachi, Rs. 300 for Lahore/Islamabad/Rawalpindi, Rs. 350 for selected major cities, and Rs. 450 for every other verified Pakistan city. The delivery fee is stored with the order so historic totals do not change when rates are edited later.

**Failure handling (both APIs):** If a request fails (no internet, timeout, server error) or returns an unexpected structure, the application catches the exception and gives a clear message. A new order cannot be placed without a verified delivery city, because a correct delivery charge is required for the final total.

## Key Technical Decisions

- **SQLAlchemy ORM for live web data:** Products, customers, orders, order items, and reviews are represented by SQLAlchemy models and persisted in MySQL. JSON/CSV files are used only for optional initial imports.
- **Composition over inheritance for Order-Customer:** An `Order` contains a `Customer`, but is not a type of `Customer` — this is a "has-a" relationship, so composition was used instead of inheritance.
- **Invalid prices default to 0, invalid quantities default to 0:** Rather than crashing on bad data, cleaning functions use `try/except` and fall back to a safe default. Products with a price of 0 are blocked from being ordered until corrected.
- **Auto-generated customer IDs:** New customers are never asked to type their own ID, to avoid accidental duplicate IDs colliding with existing records.
- **MySQL is the source of truth for the web app:** Admin changes, registrations, orders, inventory, customizations, statuses, and reviews are written through the FastAPI API to MySQL. JSON files are used only for optional initial migration.
- **Low stock vs out of stock kept separate:** Out of stock means quantity is exactly 0; low stock means quantity is above 0 but at or below a threshold (default 5). A product only appears in one category, not both.
- **Order history is database-backed:** Every completed order and its line items are committed to MySQL, including customer, quantity, customization, discount, delivery fee, stock changes, status, source, and timestamp.
- **Optional item customization:** `OrderItem` accepts an optional `customization` field, used for colour, initials, messages, sizing, packing, or other customer instructions. This is generic across all products rather than hard-coded to one category.
- **Customization review before preparation:** An order containing custom instructions starts as `Pending Review`. The admin reserves stock while checking material availability, then marks it `Processing`, sends an alternative through `Needs Customer Reply`, or cancels it. The customer can sign in, open order tracking, add an optional reply, and select **Approve alternative**; this stores their confirmation and automatically moves the order to `Processing`. A saved shop update is visible in customer tracking and emailed when SMTP is configured. Cancelling restores the reserved product stock.
- **Customer-owned reviews:** Reviews are linked to an existing customer ID, validated by the API, stored in MySQL, and displayed in both the customer shop and admin dashboard.
- **Business-meaningful primary keys in the database:** The SQLAlchemy models use the same string IDs as the JSON data (e.g. `P001`, `C001`, `O9`) as primary keys, instead of auto-incrementing integers, so the database stays consistent with the existing business ID scheme.
- **Credentials kept out of source code:** The MySQL password, admin credentials, and JWT signing secret are all loaded from a `.env` file via `python-dotenv` rather than hardcoded, and `.env` is excluded from version control — only `.env.example` (with placeholders) is committed.
- **Password hashing via `bcrypt` directly, not `passlib`:** `passlib`'s last release (2020) reads a `bcrypt.__about__.__version__` attribute that modern `bcrypt` (4.x+) no longer has, breaking every hash/verify call. Calling `bcrypt` directly avoids that.
- **Ownership enforced server-side, not just in the UI:** `create_order` and `create_review` check the JWT's identity against the request body's `customer_id`, so a logged-in customer can never place an order or post a review as someone else, even by editing the request directly. Admins are exempt, since they legitimately place orders on a customer's behalf for phone/WhatsApp sales.
- **MCP server as a thin client, not a second data layer:** `mcp_server.py` calls the same FastAPI endpoints the web frontends use (over HTTP), rather than querying MySQL directly, so stock checks, ownership checks, and validation only ever live in one place.
- **Delivery pricing is enforced server-side:** The browser displays the quote for the signed-in customer's verified city, but `create_order` recalculates it from the saved city before the database commit. A client cannot choose its own delivery amount.
- **Email verification is completed before customer access:** A pending sign-up stores its temporary data with a hashed OTP; no customer account or JWT is created until the correct code is submitted. Customer password login also needs a fresh OTP before issuing a JWT.
- **Customer profile is scoped to its owner:** The `/auth/profile` API uses the JWT customer ID, rather than an ID supplied by the browser, so a customer can view or update only their own personal and delivery details.
- **One customer action per navigation destination:** The customer navbar keeps My Orders as one dedicated action and keeps My Profile/Log out in the account area, avoiding duplicated links and keeping the header readable.
