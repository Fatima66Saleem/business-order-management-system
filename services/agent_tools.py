"""
Tool functions for the in-website AI chat agent (Groq function calling).

Each public method below becomes a "tool" the AI can call, auto-converted
from its type hints + docstring into an OpenAI-style tool schema (see
services/openai_tool_schema.py). Every method calls the SAME REST API (api_main.py) that the admin/customer web
frontends use — via HTTP, using the logged-in user's own JWT — so all
business rules (stock checks, ownership checks, validation) stay in one
place and the agent can never do more than the logged-in user could
already do by clicking through the site themselves.

Destructive tools (delete_*) take a `confirmed: bool` flag. The agent is
instructed (see services/groq_agent.py) to first call them with
confirmed=False to describe the action to the user in plain language, and
only call again with confirmed=True after the user explicitly agrees.
When a call is intercepted this way, it's recorded in
`self.pending_confirmations` so the API layer can tell the frontend to
show a Yes/No quick-reply.
"""
import os

import requests

API_BASE = os.getenv("SELF_API_BASE", "http://127.0.0.1:8000")

# Tools every logged-in role may use (read-only, no private data).
COMMON_TOOL_NAMES = {
    "list_products", "get_product", "get_product_summary",
    "filter_products", "list_reviews",
}

# Extra tools only the admin role gets.
ADMIN_TOOL_NAMES = COMMON_TOOL_NAMES | {
    "create_product", "update_product", "delete_product",
    "list_customers", "get_customer", "create_customer", "update_customer",
    "delete_customer", "lookup_customer_id",
    "list_orders", "get_order", "create_order_for_customer",
    "update_order_status", "delete_order",
    "post_review_for_customer",
}

# Extra tools only the customer role gets (all self-scoped automatically).
CUSTOMER_TOOL_NAMES = COMMON_TOOL_NAMES | {
    "get_my_orders", "place_my_order", "post_my_review",
}

DESTRUCTIVE_TOOL_NAMES = {"delete_product", "delete_customer", "delete_order"}


class AgentToolkit:
    """One instance per chat request. Bound to the caller's own JWT."""

    def __init__(self, token: str, role: str, sub: str):
        self.token = token
        self.role = role
        self.sub = sub  # admin username, or the logged-in customer's ID
        self.pending_confirmations: list[dict] = []

    # ---- internal HTTP helper ----
    def _call(self, method: str, path: str, **kwargs) -> dict:
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
        resp = requests.request(method, f"{API_BASE}{path}", headers=headers, timeout=15, **kwargs)
        if not resp.ok:
            try:
                detail = resp.json().get("detail", resp.text)
            except ValueError:
                detail = resp.text
            return {"error": f"{method} {path} failed ({resp.status_code}): {detail}"}
        return resp.json() if resp.content else {}

    def tools_for_role(self) -> list:
        names = ADMIN_TOOL_NAMES if self.role == "admin" else CUSTOMER_TOOL_NAMES
        return [getattr(self, name) for name in names]

    # ============================================================
    # SHARED (read-only, safe for both roles)
    # ============================================================
    def list_products(self, category: str = "", search: str = "") -> list[dict]:
        """List products in the shop catalogue, optionally filtered by
        category or a search term matched against name/description."""
        products = self._call("GET", "/products/")
        if isinstance(products, dict):
            return products
        if category:
            products = [p for p in products if p["category"].lower() == category.lower()]
        if search:
            term = search.lower()
            products = [p for p in products if term in p["name"].lower() or term in (p.get("description") or "").lower()]
        return products

    def get_product(self, product_id: str) -> dict:
        """Get full details of a single product by its ID (e.g. P001)."""
        return self._call("GET", f"/products/{product_id}")

    def get_product_summary(self) -> dict:
        """Get store-wide stats: total products, inventory value, category
        counts, out-of-stock and low-stock counts."""
        return self._call("GET", "/products/reports/summary")

    def filter_products(self, stock: str = "", min_price: float | None = None, max_price: float | None = None) -> list[dict]:
        """Filter products by stock level and/or price range.

        stock: "out" for out-of-stock, "low" for low stock (1-5 units), or blank for no stock filter.
        """
        params = {}
        if stock:
            params["stock"] = stock
        if min_price is not None:
            params["min_price"] = min_price
        if max_price is not None:
            params["max_price"] = max_price
        return self._call("GET", "/products/reports/filter", params=params)

    def list_reviews(self) -> list[dict]:
        """List all published customer reviews, newest first."""
        return self._call("GET", "/reviews/")

    # ============================================================
    # ADMIN ONLY
    # ============================================================
    def create_product(self, product_id: str, name: str, category: str, price: float, quantity: int, description: str = "") -> dict:
        """Add a new product to the catalogue. Not destructive — runs immediately."""
        return self._call("POST", "/products/", json={
            "product_id": product_id, "name": name, "category": category,
            "price": price, "quantity": quantity, "description": description,
        })

    def update_product(self, product_id: str, name: str | None = None, category: str | None = None,
                        price: float | None = None, quantity: int | None = None, description: str | None = None) -> dict:
        """Update one or more fields of an existing product. Not destructive — runs immediately."""
        body = {k: v for k, v in {
            "name": name, "category": category, "price": price,
            "quantity": quantity, "description": description,
        }.items() if v is not None}
        return self._call("PUT", f"/products/{product_id}", json=body)

    def delete_product(self, product_id: str, confirmed: bool = False) -> dict:
        """Permanently delete a product from the catalogue. DESTRUCTIVE.

        You must first describe exactly what will be deleted and get the
        user's explicit yes/agree in plain language, calling this with
        confirmed=False. Only call again with confirmed=True after they
        have clearly agreed.
        """
        if not confirmed:
            self.pending_confirmations.append({"tool": "delete_product", "product_id": product_id})
            return {"status": "confirmation_required",
                    "message": f"Ask the user to confirm deleting product {product_id} before proceeding. Do not delete yet."}
        result = self._call("DELETE", f"/products/{product_id}")
        if isinstance(result, dict) and result.get("error"):
            return result
        return {"status": "deleted", "product_id": product_id}

    def list_customers(self) -> list[dict]:
        """List all registered customers."""
        return self._call("GET", "/customers/")

    def get_customer(self, customer_id: str) -> dict:
        """Get details of a single customer by their ID (e.g. C001)."""
        return self._call("GET", f"/customers/{customer_id}")

    def create_customer(self, customer_id: str, customer_name: str, email: str = "", phone: str = "", address: str = "") -> dict:
        """Register a new customer (e.g. for a phone/WhatsApp order). Not destructive."""
        return self._call("POST", "/customers/", json={
            "customer_id": customer_id, "customer_name": customer_name,
            "email": email, "phone": phone, "address": address,
        })

    def update_customer(self, customer_id: str, customer_name: str | None = None, email: str | None = None,
                         phone: str | None = None, address: str | None = None) -> dict:
        """Update one or more fields of an existing customer. Not destructive."""
        body = {k: v for k, v in {
            "customer_name": customer_name, "email": email, "phone": phone, "address": address,
        }.items() if v is not None}
        return self._call("PUT", f"/customers/{customer_id}", json=body)

    def delete_customer(self, customer_id: str, confirmed: bool = False) -> dict:
        """Permanently delete a customer. DESTRUCTIVE — fails if they have
        order history. Same confirm-then-confirmed=True flow as delete_product.
        """
        if not confirmed:
            self.pending_confirmations.append({"tool": "delete_customer", "customer_id": customer_id})
            return {"status": "confirmation_required",
                    "message": f"Ask the user to confirm deleting customer {customer_id} before proceeding. Do not delete yet."}
        result = self._call("DELETE", f"/customers/{customer_id}")
        if isinstance(result, dict) and result.get("error"):
            return result
        return {"status": "deleted", "customer_id": customer_id}

    def lookup_customer_id(self, phone: str = "", email: str = "") -> dict:
        """Find a customer's ID using their registered phone number or email."""
        params = {}
        if phone:
            params["phone"] = phone
        if email:
            params["email"] = email
        return self._call("GET", "/customers/lookup", params=params)

    def list_orders(self, status: str = "") -> list[dict]:
        """List all orders, optionally filtered by status (Pending, Processing, Delivered, Cancelled)."""
        orders = self._call("GET", "/orders/")
        if isinstance(orders, dict):
            return orders
        if status:
            orders = [o for o in orders if o["status"].lower() == status.lower()]
        return orders

    def get_order(self, order_id: str) -> dict:
        """Get full details of one order, including its items and totals."""
        return self._call("GET", f"/orders/{order_id}")

    def create_order_for_customer(self, order_id: str, customer_id: str, items: list[dict], source: str = "manual") -> dict:
        """Create a new order on a customer's behalf (e.g. a phone/WhatsApp
        order). Not destructive — runs immediately.

        items: a list of {"product_id": str, "quantity": int, "customization": str|None} objects.
        """
        return self._call("POST", "/orders/", json={
            "order_id": order_id, "customer_id": customer_id, "items": items, "source": source,
        })

    def update_order_status(self, order_id: str, status: str) -> dict:
        """Update an order's status. Must be one of: Pending, Processing, Delivered, Cancelled. Not destructive."""
        return self._call("PATCH", f"/orders/{order_id}/status", json={"status": status})

    def delete_order(self, order_id: str, confirmed: bool = False) -> dict:
        """Permanently delete an order and restore its stock. DESTRUCTIVE.
        Same confirm-then-confirmed=True flow as delete_product."""
        if not confirmed:
            self.pending_confirmations.append({"tool": "delete_order", "order_id": order_id})
            return {"status": "confirmation_required",
                    "message": f"Ask the user to confirm deleting order {order_id} before proceeding. Do not delete yet."}
        result = self._call("DELETE", f"/orders/{order_id}")
        if isinstance(result, dict) and result.get("error"):
            return result
        return {"status": "deleted", "order_id": order_id}

    def post_review_for_customer(self, customer_id: str, rating: int, comment: str) -> dict:
        """Post a review on a customer's behalf (e.g. feedback given by
        phone/WhatsApp). rating must be 1-5, comment 5-1000 characters. Not destructive."""
        return self._call("POST", "/reviews/", json={
            "customer_id": customer_id, "rating": rating, "comment": comment,
        })

    # ============================================================
    # CUSTOMER ONLY — always scoped to the logged-in customer (self.sub)
    # ============================================================
    def get_my_orders(self) -> list[dict]:
        """List the logged-in customer's own past and current orders."""
        return self._call("GET", "/orders/mine")

    def place_my_order(self, items: list[dict]) -> dict:
        """Place a new order for the logged-in customer. Not destructive.

        items: a list of {"product_id": str, "quantity": int, "customization": str|None} objects.
        """
        import time
        order_id = "O" + str(int(time.time()))[-6:]
        return self._call("POST", "/orders/", json={
            "order_id": order_id, "customer_id": self.sub, "items": items, "source": "web",
        })

    def post_my_review(self, rating: int, comment: str) -> dict:
        """Post a review as the logged-in customer. rating must be 1-5,
        comment 5-1000 characters. Not destructive."""
        return self._call("POST", "/reviews/", json={
            "customer_id": self.sub, "rating": rating, "comment": comment,
        })
