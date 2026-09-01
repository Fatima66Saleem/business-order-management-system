"""
MCP (Model Context Protocol) server for Uzfa Creations.

Exposes the existing FastAPI endpoints as tools that an agentic AI
(Claude Desktop, GitHub Copilot, etc.) can call directly — e.g. "show me
low stock products", "create an order for customer C001", "mark order
O12 as Delivered".

This server does NOT touch the database directly. It calls the same
REST API (api_main.py) that the admin/customer web frontends use, so
all business rules (stock checks, discounts, validation) stay in one
place.

Run the API first:
    uvicorn api_main:app --reload

Then run this MCP server (stdio transport, for use with an MCP client):
    python mcp_server.py
"""
import os
import requests
from mcp.server.fastmcp import FastMCP

API_BASE = os.getenv("UZFA_API_BASE", "http://127.0.0.1:8000")

# Set once auth is added (see /auth/login). Admin-only tools send this
# as a Bearer token so the API can authorize the request.
_ADMIN_TOKEN: str | None = None

mcp = FastMCP("uzfa-creations")


def _headers() -> dict:
    if _ADMIN_TOKEN:
        return {"Authorization": f"Bearer {_ADMIN_TOKEN}"}
    return {}


def _request(method: str, path: str, **kwargs) -> dict:
    resp = requests.request(method, f"{API_BASE}{path}", headers=_headers(), timeout=15, **kwargs)
    if not resp.ok:
        try:
            detail = resp.json().get("detail", resp.text)
        except ValueError:
            detail = resp.text
        raise RuntimeError(f"{method} {path} failed ({resp.status_code}): {detail}")
    return resp.json() if resp.content else {}


def _upload(method: str, path: str, file_paths: list[str], field_name: str) -> dict:
    """Upload one or more local files to the API as multipart/form-data."""
    import mimetypes

    files = []
    handles = []
    try:
        for fp in file_paths:
            mime = mimetypes.guess_type(fp)[0] or "application/octet-stream"
            handle = open(fp, "rb")
            handles.append(handle)
            files.append((field_name, (os.path.basename(fp), handle, mime)))
        resp = requests.request(method, f"{API_BASE}{path}", headers=_headers(), files=files, timeout=60)
    finally:
        for handle in handles:
            handle.close()
    if not resp.ok:
        try:
            detail = resp.json().get("detail", resp.text)
        except ValueError:
            detail = resp.text
        raise RuntimeError(f"{method} {path} failed ({resp.status_code}): {detail}")
    return resp.json() if resp.content else {}


# ============================================================
# AUTH (admin login, needed before admin-only tools will work)
# ============================================================
@mcp.tool()
def admin_login(username: str, password: str) -> str:
    """Log in as the shop admin. Required once before using admin-only
    tools (create/update/delete products, orders, customers)."""
    global _ADMIN_TOKEN
    data = _request("POST", "/auth/login", json={"username": username, "password": password})
    _ADMIN_TOKEN = data["access_token"]
    return "Logged in as admin."


# ============================================================
# PRODUCTS
# ============================================================
@mcp.tool()
def list_products(category: str = "", search: str = "") -> list[dict]:
    """List products, optionally filtered by category or a name/description search term."""
    products = _request("GET", "/products/")
    if category:
        products = [p for p in products if p["category"].lower() == category.lower()]
    if search:
        term = search.lower()
        products = [p for p in products if term in p["name"].lower() or term in (p.get("description") or "").lower()]
    return products


@mcp.tool()
def get_product(product_id: str) -> dict:
    """Get full details of a single product by its ID (e.g. P001)."""
    return _request("GET", f"/products/{product_id}")


@mcp.tool()
def get_product_summary() -> dict:
    """Get store-wide stats: total products, inventory value, category counts, out-of-stock and low-stock counts."""
    return _request("GET", "/products/reports/summary")


@mcp.tool()
def filter_products(stock: str = "", min_price: float | None = None, max_price: float | None = None) -> list[dict]:
    """Filter products by stock level and/or price range.

    stock: "out" for out-of-stock, "low" for low stock (1-5 units), or leave blank for no stock filter.
    min_price / max_price: optional price bounds.
    """
    params = {}
    if stock:
        params["stock"] = stock
    if min_price is not None:
        params["min_price"] = min_price
    if max_price is not None:
        params["max_price"] = max_price
    return _request("GET", "/products/reports/filter", params=params)


@mcp.tool()
def create_product(product_id: str, name: str, category: str, price: float, quantity: int, description: str = "") -> dict:
    """[Admin only] Add a new product to the catalogue."""
    return _request("POST", "/products/", json={
        "product_id": product_id, "name": name, "category": category,
        "price": price, "quantity": quantity, "description": description,
    })


@mcp.tool()
def update_product(product_id: str, name: str | None = None, category: str | None = None,
                    price: float | None = None, quantity: int | None = None, description: str | None = None) -> dict:
    """[Admin only] Update one or more fields of an existing product."""
    body = {k: v for k, v in {
        "name": name, "category": category, "price": price,
        "quantity": quantity, "description": description,
    }.items() if v is not None}
    return _request("PUT", f"/products/{product_id}", json=body)


@mcp.tool()
def delete_product(product_id: str) -> str:
    """[Admin only] Delete a product from the catalogue."""
    _request("DELETE", f"/products/{product_id}")
    return f"Product {product_id} deleted."


@mcp.tool()
def upload_product_image(product_id: str, image_path: str) -> dict:
    """[Admin only] Set a product's main image from a local image file
    (JPG/PNG/WEBP/GIF, max 5 MB). image_path must be a path on this machine."""
    return _upload("POST", f"/products/{product_id}/image", [image_path], "image")


@mcp.tool()
def upload_product_gallery(product_id: str, image_paths: list[str]) -> dict:
    """[Admin only] Add 1-10 gallery images to a product from local image
    files. image_paths must be paths on this machine."""
    return _upload("POST", f"/products/{product_id}/gallery", image_paths, "images")


@mcp.tool()
def delete_gallery_image(product_id: str, image_id: int) -> str:
    """[Admin only] Remove one image from a product's gallery."""
    _request("DELETE", f"/products/{product_id}/gallery/{image_id}")
    return f"Gallery image {image_id} removed from {product_id}."


@mcp.tool()
def bulk_upload_products(file_path: str) -> dict:
    """[Admin only] Bulk-add or update products from a local .csv or .json
    file. Each row needs product_id, name, category, price, quantity
    (description optional). Existing product_ids are updated in place."""
    return _upload("POST", "/admin/upload/products", [file_path], "file")


@mcp.tool()
def bulk_upload_customers(file_path: str) -> dict:
    """[Admin only] Bulk-add or update customers from a local .csv or .json
    file. Each row needs customer_id, customer_name, email, address
    (phone optional). Existing customer_ids are updated in place."""
    return _upload("POST", "/admin/upload/customers", [file_path], "file")


# ============================================================
# CUSTOMERS
# ============================================================
@mcp.tool()
def list_customers() -> list[dict]:
    """List all registered customers."""
    return _request("GET", "/customers/")


@mcp.tool()
def get_customer(customer_id: str) -> dict:
    """Get details of a single customer by their ID (e.g. C001)."""
    return _request("GET", f"/customers/{customer_id}")


@mcp.tool()
def create_customer(customer_id: str, customer_name: str, email: str = "", phone: str = "", address: str = "") -> dict:
    """[Admin only] Register a new customer (e.g. for a phone/WhatsApp order)."""
    return _request("POST", "/customers/", json={
        "customer_id": customer_id, "customer_name": customer_name,
        "email": email, "phone": phone, "address": address,
    })


@mcp.tool()
def update_customer(customer_id: str, customer_name: str | None = None, email: str | None = None,
                     phone: str | None = None, address: str | None = None) -> dict:
    """[Admin only] Update one or more fields of an existing customer."""
    body = {k: v for k, v in {
        "customer_name": customer_name, "email": email, "phone": phone, "address": address,
    }.items() if v is not None}
    return _request("PUT", f"/customers/{customer_id}", json=body)


@mcp.tool()
def delete_customer(customer_id: str) -> str:
    """[Admin only] Delete a customer. Fails if they have existing order history."""
    _request("DELETE", f"/customers/{customer_id}")
    return f"Customer {customer_id} deleted."


@mcp.tool()
def lookup_customer_id(phone: str = "", email: str = "") -> dict:
    """Find a customer's ID using their registered phone number or email
    (e.g. when a returning customer calls but doesn't remember their ID)."""
    params = {}
    if phone:
        params["phone"] = phone
    if email:
        params["email"] = email
    return _request("GET", "/customers/lookup", params=params)


# ============================================================
# ORDERS
# ============================================================
@mcp.tool()
def list_orders(status: str = "") -> list[dict]:
    """List all orders, optionally filtered by status (Pending, Processing, Delivered, Cancelled)."""
    orders = _request("GET", "/orders/")
    if status:
        orders = [o for o in orders if o["status"].lower() == status.lower()]
    return orders


@mcp.tool()
def get_order(order_id: str) -> dict:
    """Get full details of one order, including its items and totals."""
    return _request("GET", f"/orders/{order_id}")


@mcp.tool()
def create_order(order_id: str, customer_id: str, items: list[dict], source: str = "manual") -> dict:
    """[Admin only] Create a new order.

    items: list of {"product_id": str, "quantity": int, "customization": str | None}
    source: "manual" for phone/WhatsApp orders placed on the customer's behalf, "web" otherwise.
    """
    return _request("POST", "/orders/", json={
        "order_id": order_id, "customer_id": customer_id, "items": items, "source": source,
    })


@mcp.tool()
def update_order_status(order_id: str, status: str) -> dict:
    """[Admin only] Update an order's status. Must be one of: Pending, Processing, Delivered, Cancelled."""
    return _request("PATCH", f"/orders/{order_id}/status", json={"status": status})


@mcp.tool()
def delete_order(order_id: str) -> str:
    """[Admin only] Delete an order and restore its stock."""
    _request("DELETE", f"/orders/{order_id}")
    return f"Order {order_id} deleted and stock restored."


# ============================================================
# REVIEWS
# ============================================================
@mcp.tool()
def list_reviews() -> list[dict]:
    """List all customer reviews, newest first."""
    return _request("GET", "/reviews/")


@mcp.tool()
def create_review(customer_id: str, rating: int, comment: str) -> dict:
    """[Admin only] Post a review on a customer's behalf (e.g. when they
    give feedback by phone/WhatsApp). rating must be 1-5, comment 5-1000 chars."""
    return _request("POST", "/reviews/", json={
        "customer_id": customer_id, "rating": rating, "comment": comment,
    })


if __name__ == "__main__":
    mcp.run()
