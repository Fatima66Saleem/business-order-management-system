const API_URL = "http://127.0.0.1:8000";

// ==========================================================
// TAB SWITCHING
// ==========================================================
const navButtons = document.querySelectorAll(".nav-btn");
const tabContents = document.querySelectorAll(".tab-content");

navButtons.forEach(button => {
    button.addEventListener("click", () => {
        navButtons.forEach(btn => btn.classList.remove("active"));
        tabContents.forEach(section => section.classList.remove("active"));

        button.classList.add("active");
        const tabName = button.getAttribute("data-tab");
        document.getElementById(tabName).classList.add("active");

        // Load fresh data whenever a tab is opened
        if (tabName === "products") loadProducts();
        if (tabName === "customers") loadCustomers();
        if (tabName === "orders") { loadOrders(); populateCustomerDropdown(); }
    });
});


// ==========================================================
// PRODUCTS
// ==========================================================

async function loadProducts() {
    const response = await fetch(`${API_URL}/products/`);
    const products = await response.json();

    const tableBody = document.getElementById("products-table-body");
    tableBody.innerHTML = "";

    let lowStockCount = 0;
    let outOfStockCount = 0;

    products.forEach(product => {
        if (product.quantity === 0) outOfStockCount++;
        else if (product.quantity <= 5) lowStockCount++;

        const row = document.createElement("tr");
        row.innerHTML = `
            <td>${product.product_id}</td>
            <td>${product.name}</td>
            <td>${product.category}</td>
            <td>Rs. ${product.price}</td>
            <td>${product.quantity}</td>
            <td><button class="delete-btn" onclick="deleteProduct('${product.product_id}')">Delete</button></td>
        `;
        tableBody.appendChild(row);
    });

    document.getElementById("stat-total-products").textContent = products.length;
    document.getElementById("stat-low-stock").textContent = lowStockCount;
    document.getElementById("stat-out-of-stock").textContent = outOfStockCount;
}

document.getElementById("product-form").addEventListener("submit", async (event) => {
    event.preventDefault();

    const newProduct = {
        product_id: document.getElementById("product-id").value,
        name: document.getElementById("product-name").value,
        category: document.getElementById("product-category").value,
        price: parseFloat(document.getElementById("product-price").value),
        quantity: parseInt(document.getElementById("product-quantity").value),
        description: document.getElementById("product-description").value
    };

    const response = await fetch(`${API_URL}/products/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(newProduct)
    });

    if (response.ok) {
        event.target.reset();
        loadProducts();
    } else {
        const error = await response.json();
        alert("Error: " + error.detail);
    }
});

async function deleteProduct(productId) {
    if (!confirm(`Delete product ${productId}?`)) return;
    await fetch(`${API_URL}/products/${productId}`, { method: "DELETE" });
    loadProducts();
}


// ==========================================================
// CUSTOMERS
// ==========================================================

async function loadCustomers() {
    const response = await fetch(`${API_URL}/customers/`);
    const customers = await response.json();

    const tableBody = document.getElementById("customers-table-body");
    tableBody.innerHTML = "";

    customers.forEach(customer => {
        const row = document.createElement("tr");
        row.innerHTML = `
            <td>${customer.customer_id}</td>
            <td>${customer.customer_name}</td>
            <td>${customer.email || "-"}</td>
            <td>${customer.phone || "-"}</td>
            <td>${customer.address || "-"}</td>
            <td><button class="delete-btn" onclick="deleteCustomer('${customer.customer_id}')">Delete</button></td>
        `;
        tableBody.appendChild(row);
    });
}

document.getElementById("customer-form").addEventListener("submit", async (event) => {
    event.preventDefault();

    const newCustomer = {
        customer_id: document.getElementById("customer-id").value,
        customer_name: document.getElementById("customer-name").value,
        email: document.getElementById("customer-email").value,
        phone: document.getElementById("customer-phone").value,
        address: document.getElementById("customer-address").value
    };

    const response = await fetch(`${API_URL}/customers/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(newCustomer)
    });

    if (response.ok) {
        event.target.reset();
        loadCustomers();
    } else {
        const error = await response.json();
        alert("Error: " + error.detail);
    }
});

async function deleteCustomer(customerId) {
    if (!confirm(`Delete customer ${customerId}?`)) return;
    await fetch(`${API_URL}/customers/${customerId}`, { method: "DELETE" });
    loadCustomers();
}


// ==========================================================
// ORDERS
// ==========================================================

// Fills the customer dropdown in the "Create Order" form
async function populateCustomerDropdown() {
    const response = await fetch(`${API_URL}/customers/`);
    const customers = await response.json();

    const dropdown = document.getElementById("order-customer");
    dropdown.innerHTML = `<option value="">Select customer...</option>`;

    customers.forEach(customer => {
        const option = document.createElement("option");
        option.value = customer.customer_id;
        option.textContent = `${customer.customer_id} — ${customer.customer_name}`;
        dropdown.appendChild(option);
    });
}

// Adds one blank "item row" (product ID + quantity + customization) to the order form
document.getElementById("add-item-btn").addEventListener("click", () => {
    const itemsList = document.getElementById("order-items-list");

    const row = document.createElement("div");
    row.className = "order-item-row";
    row.innerHTML = `
        <input type="text" class="item-product-id" placeholder="Product ID (e.g. P001)" required>
        <input type="number" class="item-quantity" placeholder="Qty" min="1" required>
        <input type="text" class="item-customization" placeholder="Customization (optional)">
        <button type="button" onclick="this.parentElement.remove()">✕</button>
    `;
    itemsList.appendChild(row);
});

document.getElementById("order-form").addEventListener("submit", async (event) => {
    event.preventDefault();

    // Collect every item row currently in the form
    const itemRows = document.querySelectorAll(".order-item-row");
    const items = [];

    itemRows.forEach(row => {
        items.push({
            product_id: row.querySelector(".item-product-id").value,
            quantity: parseInt(row.querySelector(".item-quantity").value),
            customization: row.querySelector(".item-customization").value || null
        });
    });

    if (items.length === 0) {
        alert("Add at least one item to the order.");
        return;
    }

    const newOrder = {
        order_id: document.getElementById("order-id").value,
        customer_id: document.getElementById("order-customer").value,
        items: items
    };

    const response = await fetch(`${API_URL}/orders/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(newOrder)
    });

    if (response.ok) {
        event.target.reset();
        document.getElementById("order-items-list").innerHTML = "";
        loadOrders();
        loadProducts();   // stock changed, so refresh products too
    } else {
        const error = await response.json();
        alert("Error: " + JSON.stringify(error.detail));
    }
});

async function loadOrders() {
    const response = await fetch(`${API_URL}/orders/`);
    const orders = await response.json();

    const ordersList = document.getElementById("orders-list");
    ordersList.innerHTML = "";

    orders.forEach(order => {
        const card = document.createElement("div");
        card.className = "order-card";

        let itemsHtml = "";
        order.items.forEach(item => {
            itemsHtml += `<div class="order-item-line">${item.product_id} × ${item.quantity} — Rs. ${item.item_total}${item.customization ? ` (${item.customization})` : ""}</div>`;
        });

        card.innerHTML = `
            <div class="order-card-header">
                <h3>${order.order_id} — Customer: ${order.customer_id}</h3>
                <span class="order-total">Rs. ${order.total}</span>
            </div>
            ${itemsHtml}
            <div class="order-item-line">Subtotal: Rs. ${order.subtotal} | Discount: Rs. ${order.discount}</div>
        `;
        ordersList.appendChild(card);
    });
}


// ==========================================================
// RUN ON PAGE LOAD
// ==========================================================
loadProducts();