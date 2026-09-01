/* ============================================================
   UZFA CREATIONS — ADMIN PANEL JS (Enhanced)
   ============================================================ */

const API = "http://127.0.0.1:8000";

// ── Globals ──────────────────────────────────────────────────
let allProducts = [];
let allCustomers = [];
let allOrders = [];
let isDarkMode = false;
let adminToken = localStorage.getItem("uzfa_admin_token") || null;

// Falls back to a placeholder icon when a product's stored image file is missing
function handleImageError(img, placeholderHtml) {
    img.outerHTML = placeholderHtml;
}

function escapeHtml(value) {
    const element = document.createElement("div");
    element.textContent = value || "";
    return element.innerHTML;
}

// ============================================================
// AUTH
// ============================================================
function authHeader() {
    return adminToken ? { Authorization: `Bearer ${adminToken}` } : {};
}

function showApp() {
    document.getElementById("login-screen").classList.add("hidden");
    document.getElementById("app-layout").classList.remove("hidden");
    document.getElementById("agent-bubble").classList.remove("hidden");
    loadDashboard();
    populateCustomerSelect();
}

function showLogin() {
    document.getElementById("app-layout").classList.add("hidden");
    document.getElementById("login-screen").classList.remove("hidden");
    document.getElementById("agent-bubble").classList.add("hidden");
    document.getElementById("agent-panel").classList.add("hidden");
}

function logout() {
    adminToken = null;
    localStorage.removeItem("uzfa_admin_token");
    resetAgentChat();
    showLogin();
}

document.getElementById("login-form").addEventListener("submit", async e => {
    e.preventDefault();
    const errorEl = document.getElementById("login-error");
    errorEl.classList.add("hidden");

    const username = document.getElementById("login-username").value.trim();
    const password = document.getElementById("login-password").value;

    try {
        const res = await fetch(`${API}/auth/login`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username, password })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "Login failed");
        if (data.role !== "admin") throw new Error("This account is not an admin account");

        adminToken = data.access_token;
        localStorage.setItem("uzfa_admin_token", adminToken);
        e.target.reset();
        showApp();
    } catch (err) {
        errorEl.textContent = err.message;
        errorEl.classList.remove("hidden");
    }
});

document.getElementById("logout-btn").addEventListener("click", logout);

if (adminToken) {
    showApp();
} else {
    showLogin();
}

// ============================================================
// TOAST
// ============================================================
function toast(msg, type = "success") {
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = msg;
    document.getElementById("toast-container").appendChild(el);
    setTimeout(() => {
        el.style.opacity = '0';
        el.style.transform = 'translateX(120px)';
        setTimeout(() => el.remove(), 400);
    }, 3500);
}

// ============================================================
// MODAL
// ============================================================
function openModal(id) {
    document.getElementById(id).classList.remove("hidden");
    document.body.style.overflow = 'hidden';
}

function closeModal(id) {
    document.getElementById(id).classList.add("hidden");
    document.body.style.overflow = '';
}

function closeConfirmModal() {
    closeModal("confirm-modal");
}

let confirmCallback = null;

function showConfirm(title, msg, cb) {
    document.getElementById("confirm-title").textContent = title;
    document.getElementById("confirm-msg").textContent = msg;
    confirmCallback = cb;
    openModal("confirm-modal");
}

document.getElementById("confirm-yes-btn").addEventListener("click", () => {
    if (confirmCallback) {
        confirmCallback();
        confirmCallback = null;
    }
    closeConfirmModal();
});

// ============================================================
// TAB SWITCHING
// ============================================================
const tabNames = {
    dashboard: "Dashboard",
    products: "Products",
    customers: "Customers",
    orders: "Orders",
    reviews: "Reviews",
    upload: "Upload Data",
    settings: "Settings"
};

document.querySelectorAll(".nav-item").forEach(btn => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".nav-item").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".tab-pane").forEach(p => p.classList.remove("active"));

        btn.classList.add("active");
        const tab = btn.dataset.tab;
        document.getElementById(tab).classList.add("active");
        document.getElementById("topbar-title").textContent = tabNames[tab] || tab;

        // Close sidebar on mobile
        document.getElementById("sidebar").classList.remove("open");

        if (tab === "dashboard") loadDashboard();
        if (tab === "products") loadProducts();
        if (tab === "customers") loadCustomers();
        if (tab === "orders") {
            loadOrders();
            populateCustomerSelect();
        }
        if (tab === "reviews") loadReviews();
    });
});

// Hamburger
document.getElementById("hamburger-btn").addEventListener("click", () => {
    document.getElementById("sidebar").classList.toggle("open");
});

// Close sidebar on outside click (mobile)
document.addEventListener("click", (e) => {
    const sidebar = document.getElementById("sidebar");
    const hamburger = document.getElementById("hamburger-btn");
    if (window.innerWidth <= 768 &&
        !sidebar.contains(e.target) &&
        !hamburger.contains(e.target) &&
        sidebar.classList.contains("open")) {
        sidebar.classList.remove("open");
    }
});

// ============================================================
// API HELPERS
// ============================================================
async function apiFetch(path, options = {}) {
    const res = await fetch(`${API}${path}`, {
        ...options,
        headers: {
            'Content-Type': 'application/json',
            ...authHeader(),
            ...(options.headers || {})
        }
    });
    if (res.status === 401) {
        logout();
        throw new Error("Session expired, please log in again");
    }
    if (!res.ok) {
        let detail = "Request failed";
        try {
            const j = await res.json();
            detail = j.detail || JSON.stringify(j);
        } catch {}
        throw new Error(detail);
    }
    return res.json();
}

// ============================================================
// DASHBOARD
// ============================================================
async function loadDashboard() {
    try {
        const [products, customers, orders, summary] = await Promise.all([
            apiFetch("/products/"),
            apiFetch("/customers/"),
            apiFetch("/orders/"),
            apiFetch("/products/reports/summary")
        ]);

        allProducts = products;
        allCustomers = customers;
        allOrders = orders;

        // KPI with counter animation
        animateCounter("d-products", products.length);
        animateCounter("d-customers", customers.length);
        animateCounter("d-orders", orders.length);

        const revenue = orders.reduce((s, o) => s + o.total, 0);
        animateCounter("d-revenue", revenue, true);
        animateCounter("d-inventory-value", summary.inventory_value, true);

        // Stock alerts
        const alertEl = document.getElementById("stock-alerts-list");
        const lowProds = products.filter(p => p.quantity <= 5);
        if (lowProds.length === 0) {
            alertEl.innerHTML = `<div class="empty-state">✅ All products have good stock!</div>`;
        } else {
            alertEl.innerHTML = lowProds.map(p => `
                <div class="stock-alert-item">
                    <span>${p.name} <small style="color:var(--muted)">(${p.product_id})</small></span>
                    <span class="qty-badge ${p.quantity === 0 ? 'out' : 'low'}">${p.quantity === 0 ? 'OUT' : p.quantity + ' left'}</span>
                </div>
            `).join("");
        }

        // Recent orders
        const recentEl = document.getElementById("recent-orders-list");
        const recent = [...orders].reverse().slice(0, 5);
        if (recent.length === 0) {
            recentEl.innerHTML = `<div class="empty-state">No orders yet</div>`;
        } else {
            recentEl.innerHTML = recent.map(o => `
                <div class="recent-order-item">
                    <div>
                        <div style="font-weight:700">${o.order_id}</div>
                        <div style="color:var(--muted);font-size:.8rem">${o.customer_name || o.customer_id}</div>
                    </div>
                    <div style="text-align:right">
                        <div style="font-weight:700;color:var(--pink)">Rs. ${o.total.toLocaleString()}</div>
                        <span class="status-badge ${o.status}">${o.status}</span>
                    </div>
                </div>
            `).join("");
        }

    } catch (e) {
        toast("Could not load dashboard: " + e.message, "error");
    }
}

// Counter animation
function animateCounter(id, target, isCurrency = false) {
    const el = document.getElementById(id);
    let current = 0;
    const duration = 800;
    const steps = 30;
    const increment = target / steps;
    const interval = duration / steps;

    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            current = target;
            clearInterval(timer);
        }
        if (isCurrency) {
            el.textContent = "Rs. " + Math.round(current).toLocaleString("en-PK", { maximumFractionDigits: 0 });
        } else {
            el.textContent = Math.round(current);
        }
    }, interval);
}

// ============================================================
// PRODUCTS
// ============================================================
async function loadProducts() {
    try {
        allProducts = await apiFetch("/products/");
        renderProducts(getFilteredProducts());
        renderCategoryCounts();
    } catch (e) {
        toast("Failed to load products: " + e.message, "error");
    }
}

function getFilteredProducts() {
    const query = document.getElementById("product-search").value.toLowerCase();
    const stock = document.getElementById("product-stock-filter").value;
    const min = Number(document.getElementById("product-min-price").value) || 0;
    const maxValue = document.getElementById("product-max-price").value;
    const max = maxValue === "" ? Infinity : Number(maxValue);
    return allProducts.filter(product =>
        (!query || `${product.product_id} ${product.name} ${product.category}`.toLowerCase().includes(query)) &&
        (!stock || (stock === "out" ? product.quantity === 0 : product.quantity > 0 && product.quantity <= 5)) &&
        product.price >= min && product.price <= max
    );
}

function renderCategoryCounts() {
    const counts = {};
    allProducts.forEach(product => { counts[product.category] = (counts[product.category] || 0) + 1; });
    document.getElementById("category-counts").innerHTML = Object.entries(counts)
        .map(([category, count]) => `<span>${category}: <strong>${count}</strong></span>`).join("");
}

function renderProducts(list) {
    const tbody = document.getElementById("products-tbody");
    const empty = document.getElementById("products-empty");

    let low = 0,
        out = 0;
    allProducts.forEach(p => {
        if (p.quantity === 0) out++;
        else if (p.quantity <= 5) low++;
    });

    document.getElementById("s-total").textContent = allProducts.length;
    document.getElementById("s-low").textContent = low;
    document.getElementById("s-out").textContent = out;

    if (list.length === 0) {
        tbody.innerHTML = "";
        empty.classList.remove("hidden");
        return;
    }
    empty.classList.add("hidden");

    tbody.innerHTML = list.map(p => {
        const qtyClass = p.quantity === 0 ? "out" : p.quantity <= 5 ? "low" : "ok";
        const productId = encodeURIComponent(String(p.product_id));
        const name = escapeHtml(p.name);
        const category = escapeHtml(p.category);
        const description = escapeHtml(p.description || "—");
        return `
        <tr>
            <td>${p.image_url ? `<img class="product-thumb" src="${API}${p.image_url}" alt="${name}" onerror="handleImageError(this, '&lt;span class=&quot;product-thumb-placeholder&quot;&gt;🌸&lt;/span&gt;')">` : '<span class="product-thumb-placeholder">🌸</span>'}</td>
            <td><strong>${escapeHtml(p.product_id)}</strong></td>
            <td>${name}</td>
            <td>${category}</td>
            <td><strong>Rs. ${p.price.toLocaleString()}</strong></td>
            <td><span class="qty-badge ${qtyClass}">${p.quantity}</span></td>
            <td style="max-width:120px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${description}</td>
            <td>
                <button class="action-btn edit"   onclick="openEditProduct(decodeURIComponent('${productId}'))">✏️ Edit</button>
                <button class="action-btn delete" onclick="confirmDeleteProduct(decodeURIComponent('${productId}'))">🗑️ Del</button>
            </td>
        </tr>`;
    }).join("");
}

async function uploadProductGallery(productId, files) {
    if (!files || files.length === 0) return;
    const formData = new FormData();
    Array.from(files).forEach(file => formData.append("images", file));
    const response = await fetch(`${API}/products/${productId}/gallery`, { method: "POST", headers: authHeader(), body: formData });
    if (!response.ok) {
        const result = await response.json();
        throw new Error(result.detail || "Image gallery upload failed");
    }
}

function showImagePreviews(inputId, previewId) {
    const input = document.getElementById(inputId);
    const preview = document.getElementById(previewId);
    if (!input || !preview) return;
    preview.innerHTML = Array.from(input.files).slice(0, 10).map(file => {
        const url = URL.createObjectURL(file);
        return `<span class="image-preview-item"><img src="${url}" alt="Selected product image" /><small>${file.name}</small></span>`;
    }).join("");
}

function showCurrentProductImages(product) {
    const preview = document.getElementById("edit-current-images");
    const images = product.image_items?.length ? product.image_items : (product.image_url ? [{ image_url: product.image_url }] : []);
    preview.innerHTML = images.length
        ? `<span class="image-preview-label">Current gallery (${images.length})</span>` + images.map(image => `<span class="image-preview-item"><img src="${API}${image.image_url}" alt="Current product image" /><small>Saved image</small>${image.id ? `<button type="button" class="remove-image-btn" onclick="deleteProductGalleryImage('${product.product_id}', ${image.id})">Remove</button>` : ""}</span>`).join("")
        : `<span class="image-preview-label">No saved images yet</span>`;
}

async function deleteProductGalleryImage(productId, imageId) {
    if (!confirm("Remove this image from the product gallery?")) return;
    try {
        await apiFetch(`/products/${productId}/gallery/${imageId}`, { method: "DELETE" });
        toast("Gallery image removed");
        await loadProducts();
        openEditProduct(productId);
    } catch (error) {
        toast("Could not remove image: " + error.message, "error");
    }
}

document.getElementById("p-image").addEventListener("change", () => showImagePreviews("p-image", "new-image-preview"));
document.getElementById("edit-product-image").addEventListener("change", () => showImagePreviews("edit-product-image", "edit-image-preview"));

// Add product
document.getElementById("product-form").addEventListener("submit", async e => {
    e.preventDefault();
    const body = {
        product_id: document.getElementById("p-id").value.trim(),
        name: document.getElementById("p-name").value.trim(),
        category: document.getElementById("p-cat").value.trim(),
        price: parseFloat(document.getElementById("p-price").value),
        quantity: parseInt(document.getElementById("p-qty").value),
        description: document.getElementById("p-desc").value.trim()
    };

    if (!body.product_id || !body.name || !body.category || isNaN(body.price) || isNaN(body.quantity)) {
        toast("Please fill all required fields", "error");
        return;
    }

    try {
        await apiFetch("/products/", {
            method: "POST",
            body: JSON.stringify(body)
        });
        await uploadProductGallery(body.product_id, document.getElementById("p-image").files);
        e.target.reset();
        toast("Product added successfully! 📦");
        loadProducts();
    } catch (err) {
        toast("Error: " + err.message, "error");
    }
});

// Edit product
function openEditProduct(productId) {
    const p = allProducts.find(x => x.product_id === productId);
    if (!p) {
        toast("Product not found", "error");
        return;
    }
    document.getElementById("edit-product-id").value = p.product_id;
    document.getElementById("edit-product-name").value = p.name;
    document.getElementById("edit-product-category").value = p.category;
    document.getElementById("edit-product-price").value = p.price;
    document.getElementById("edit-product-quantity").value = p.quantity;
    document.getElementById("edit-product-desc").value = p.description || "";
    document.getElementById("edit-product-image").value = "";
    showCurrentProductImages(p);
    document.getElementById("edit-image-preview").innerHTML = "";
    openModal("edit-product-modal");
}

document.getElementById("edit-product-form").addEventListener("submit", async e => {
    e.preventDefault();
    const id = document.getElementById("edit-product-id").value;
    const body = {
        name: document.getElementById("edit-product-name").value.trim(),
        category: document.getElementById("edit-product-category").value.trim(),
        price: parseFloat(document.getElementById("edit-product-price").value),
        quantity: parseInt(document.getElementById("edit-product-quantity").value),
        description: document.getElementById("edit-product-desc").value.trim()
    };

    try {
        await apiFetch(`/products/${id}`, {
            method: "PUT",
            body: JSON.stringify(body)
        });
        await uploadProductGallery(id, document.getElementById("edit-product-image").files);
        closeModal("edit-product-modal");
        toast("Product updated! ✏️");
        loadProducts();
    } catch (err) {
        toast("Error: " + err.message, "error");
    }
});

// Delete product
function confirmDeleteProduct(id) {
    showConfirm("Delete Product?", `Are you sure you want to delete product "${id}"?`, async () => {
        try {
            await apiFetch(`/products/${id}`, { method: "DELETE" });
            toast("Product deleted 🗑️");
            loadProducts();
        } catch (err) {
            toast("Error: " + err.message, "error");
        }
    });
}

// Search products
document.getElementById("product-search").addEventListener("input", e => {
    renderProducts(getFilteredProducts());
});

["product-stock-filter", "product-min-price", "product-max-price"].forEach(id => {
    document.getElementById(id).addEventListener("input", () => renderProducts(getFilteredProducts()));
});

// ============================================================
// CUSTOMERS
// ============================================================
async function loadCustomers() {
    try {
        allCustomers = await apiFetch("/customers/");
        renderCustomers(allCustomers);
    } catch (e) {
        toast("Failed to load customers: " + e.message, "error");
    }
}

function renderCustomers(list) {
    const tbody = document.getElementById("customers-tbody");
    const empty = document.getElementById("customers-empty");

    if (list.length === 0) {
        tbody.innerHTML = "";
        empty.classList.remove("hidden");
        return;
    }
    empty.classList.add("hidden");

    tbody.innerHTML = list.map(c => `
        <tr>
            <td><strong>${c.customer_id}</strong></td>
            <td>${c.customer_name}</td>
            <td>${c.email || "—"}</td>
            <td>${c.phone || "—"}</td>
            <td>${c.address || "—"}</td>
            <td>${c.delivery_address || "—"}</td>
            <td>
                <button class="action-btn edit"   onclick="openEditCustomer('${c.customer_id}')">✏️ Edit</button>
                <button class="action-btn delete" onclick="confirmDeleteCustomer('${c.customer_id}')">🗑️ Del</button>
            </td>
        </tr>
    `).join("");
}

// Add customer with city verification
document.getElementById("customer-form").addEventListener("submit", async e => {
    e.preventDefault();

    const address = document.getElementById("c-address").value.trim();
    let verifiedAddress = address;

    // Try to verify city using geocoding API
    if (address) {
        try {
            const cityInfo = await verifyCity(address);
            if (cityInfo) {
                verifiedAddress = `${cityInfo.name}, ${cityInfo.country}`;
                toast(`✅ Location verified: ${cityInfo.name}, ${cityInfo.country}`, "success");
            } else {
                toast(`⚠️ Could not verify "${address}" — saving as entered`, "info");
            }
        } catch {
            toast(`⚠️ City verification unavailable — saving as entered`, "info");
        }
    }

    const body = {
        customer_id: document.getElementById("c-id").value.trim(),
        customer_name: document.getElementById("c-name").value.trim(),
        email: document.getElementById("c-email").value.trim(),
        phone: document.getElementById("c-phone").value.trim(),
        address: verifiedAddress,
        delivery_address: document.getElementById("c-delivery-address").value.trim()
    };

    try {
        await apiFetch("/customers/", {
            method: "POST",
            body: JSON.stringify(body)
        });
        e.target.reset();
        toast("Customer registered! 👥");
        loadCustomers();
    } catch (err) {
        toast("Error: " + err.message, "error");
    }
});

// City verification API
async function verifyCity(cityName) {
    try {
        const response = await fetch(
            `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(cityName)}&count=1`
        );
        const data = await response.json();
        if (data.results && data.results.length > 0) {
            const result = data.results[0];
            return {
                name: result.name,
                country: result.country,
                latitude: result.latitude,
                longitude: result.longitude
            };
        }
        return null;
    } catch {
        return null;
    }
}

// Edit customer
function openEditCustomer(customerId) {
    const c = allCustomers.find(x => x.customer_id === customerId);
    if (!c) {
        toast("Customer not found", "error");
        return;
    }
    document.getElementById("edit-customer-id").value = c.customer_id;
    document.getElementById("edit-customer-name").value = c.customer_name;
    document.getElementById("edit-customer-email").value = c.email || "";
    document.getElementById("edit-customer-phone").value = c.phone || "";
    document.getElementById("edit-customer-address").value = c.address || "";
    document.getElementById("edit-customer-delivery-address").value = c.delivery_address || "";
    openModal("edit-customer-modal");
}

document.getElementById("edit-customer-form").addEventListener("submit", async e => {
    e.preventDefault();
    const id = document.getElementById("edit-customer-id").value;
    const body = {
        customer_name: document.getElementById("edit-customer-name").value.trim(),
        email: document.getElementById("edit-customer-email").value.trim(),
        phone: document.getElementById("edit-customer-phone").value.trim(),
        address: document.getElementById("edit-customer-address").value.trim(),
        delivery_address: document.getElementById("edit-customer-delivery-address").value.trim()
    };

    try {
        await apiFetch(`/customers/${id}`, {
            method: "PUT",
            body: JSON.stringify(body)
        });
        closeModal("edit-customer-modal");
        toast("Customer updated! ✏️");
        loadCustomers();
    } catch (err) {
        toast("Error: " + err.message, "error");
    }
});

function confirmDeleteCustomer(id) {
    showConfirm("Delete Customer?", `Are you sure you want to delete customer "${id}"?`, async () => {
        try {
            await apiFetch(`/customers/${id}`, { method: "DELETE" });
            toast("Customer deleted 🗑️");
            loadCustomers();
        } catch (err) {
            toast("Error: " + err.message, "error");
        }
    });
}

// Search customers
document.getElementById("customer-search").addEventListener("input", e => {
    const q = e.target.value.toLowerCase();
    const filtered = allCustomers.filter(c =>
        c.customer_id.toLowerCase().includes(q) ||
        c.customer_name.toLowerCase().includes(q) ||
        (c.email || "").toLowerCase().includes(q)
    );
    renderCustomers(filtered);
});

// ============================================================
// ORDERS
// ============================================================
async function populateCustomerSelect() {
    try {
        const customers = await apiFetch("/customers/");
        const sel = document.getElementById("o-customer");
        sel.innerHTML = `<option value="">Select customer...</option><option value="__new__">+ Add new customer</option>` +
            customers.map(c => `<option value="${c.customer_id}">${c.customer_id} — ${c.customer_name}</option>`).join("");
    } catch {}
}

document.getElementById("o-customer").addEventListener("change", event => {
    const isNewCustomer = event.target.value === "__new__";
    const fields = document.getElementById("new-order-customer-fields");
    fields.classList.toggle("hidden", !isNewCustomer);
    ["o-new-customer-name", "o-new-customer-phone", "o-new-customer-city", "o-new-customer-address"].forEach(id => {
        document.getElementById(id).required = isNewCustomer;
    });
});

// Add item row to order form
document.getElementById("add-item-btn").addEventListener("click", () => {
    const productOptions = allProducts.map(p =>
        `<option value="${p.product_id}">${p.name} (${p.product_id}) — Rs.${p.price} | Stock: ${p.quantity}</option>`
    ).join("");

    const row = document.createElement("div");
    row.className = "order-item-row";
    row.innerHTML = `
        <select class="item-product-sel" required>
            <option value="">Select product...</option>
            ${productOptions}
        </select>
        <input type="number" class="item-qty" placeholder="Qty" min="1" value="1" required />
        <input type="text" class="item-custom" placeholder="Customization (optional)" />
        <button type="button" class="remove-btn" onclick="this.parentElement.remove()">✕</button>
    `;
    document.getElementById("order-items-container").appendChild(row);
});

// Auto-generate order ID
document.getElementById("o-id").addEventListener("focus", function() {
    if (!this.value) {
        const count = allOrders.length + 1;
        this.value = "O" + count;
    }
});

// Create order
document.getElementById("order-form").addEventListener("submit", async e => {
    e.preventDefault();

    const rows = document.querySelectorAll(".order-item-row");
    if (rows.length === 0) {
        toast("Add at least one item!", "error");
        return;
    }

    const items = [];
    let valid = true;
    rows.forEach(row => {
        const pid = row.querySelector(".item-product-sel").value;
        const qty = parseInt(row.querySelector(".item-qty").value);
        const cus = row.querySelector(".item-custom").value.trim();
        if (!pid || !qty) { valid = false; return; }
        items.push({ product_id: pid, quantity: qty, customization: cus || null });
    });

    if (!valid) {
        toast("Please fill all item fields", "error");
        return;
    }

    let customerId = document.getElementById("o-customer").value;
    if (!customerId) {
        toast("Select a customer or add a new one", "error");
        return;
    }

    try {
        if (customerId === "__new__") {
            const name = document.getElementById("o-new-customer-name").value.trim();
            const phone = document.getElementById("o-new-customer-phone").value.trim();
            const email = document.getElementById("o-new-customer-email").value.trim();
            const city = document.getElementById("o-new-customer-city").value.trim();
            const deliveryAddress = document.getElementById("o-new-customer-address").value.trim();
            if (!name || !phone || !city || deliveryAddress.length < 8) {
                toast("Enter the new customer's name, phone, Pakistan city, and complete address", "error");
                return;
            }
            customerId = "C" + Date.now().toString().slice(-8);
            await apiFetch("/customers/", {
                method: "POST",
                body: JSON.stringify({
                    customer_id: customerId,
                    customer_name: name,
                    phone,
                    email: email || null,
                    address: city,
                    delivery_address: deliveryAddress
                })
            });
            await populateCustomerSelect();
            document.getElementById("o-customer").value = customerId;
        }

        const body = {
        order_id: document.getElementById("o-id").value.trim(),
        customer_id: customerId,
        source: document.getElementById("o-source").value,
        items
        };

        await apiFetch("/orders/", {
            method: "POST",
            body: JSON.stringify(body)
        });
        e.target.reset();
        document.getElementById("order-items-container").innerHTML = "";
        toast("Order created! 🧾");
        loadOrders();
        loadProducts();
        populateCustomerSelect();
    } catch (err) {
        toast("Error: " + err.message, "error");
    }
});

// Load orders
async function loadOrders() {
    try {
        allOrders = await apiFetch("/orders/");
        renderOrders(allOrders);
    } catch (e) {
        toast("Failed to load orders: " + e.message, "error");
    }
}

async function loadReviews() {
    try {
        const reviews = await apiFetch("/reviews/");
        const list = document.getElementById("admin-reviews-list");
        document.getElementById("admin-reviews-count").textContent = reviews.length;
        if (!reviews.length) {
            document.getElementById("admin-reviews-average").textContent = "—";
            list.innerHTML = `<div class="empty-state">No customer reviews yet</div>`;
            return;
        }
        const average = reviews.reduce((sum, review) => sum + review.rating, 0) / reviews.length;
        document.getElementById("admin-reviews-average").textContent = average.toFixed(1) + " / 5";
        list.innerHTML = reviews.map(review => `
            <article class="admin-review-card">
                <div class="admin-review-top"><strong>${review.customer_name}</strong><span class="stars">${"★".repeat(review.rating)}${"☆".repeat(5 - review.rating)}</span></div>
                <p>${review.comment}</p>
                <small>${review.created_at ? new Date(review.created_at).toLocaleDateString("en-PK") : ""} · ${review.customer_id}</small>
            </article>
        `).join("");
    } catch (error) {
        toast("Could not load reviews: " + error.message, "error");
    }
}

function renderOrders(list) {
    const container = document.getElementById("orders-list");
    const empty = document.getElementById("orders-empty");

    if (list.length === 0) {
        container.innerHTML = "";
        empty.classList.remove("hidden");
        return;
    }
    empty.classList.add("hidden");

    container.innerHTML = [...list].reverse().map(o => {
        const itemLines = o.items.map(it =>
            `<div class="order-item-line">${it.product_image_url ? `<img class="order-item-image" src="${API}${it.product_image_url}" alt="${it.product_name || it.product_id}" onerror="handleImageError(this, '&lt;span class=&quot;order-item-image-placeholder&quot;&gt;🌸&lt;/span&gt;')">` : '<span class="order-item-image-placeholder">🌸</span>'}<span>${it.product_name || it.product_id} × ${it.quantity} = Rs. ${it.item_total.toLocaleString()}${it.customization ? ` <em>(${it.customization})</em>` : ""}</span></div>`
        ).join("");

        const date = o.created_at ? new Date(o.created_at).toLocaleDateString("en-PK", { day: "numeric", month: "short", year: "numeric" }) : "";
        const sourceBadge = o.source === "manual"
            ? `<span class="source-badge manual">📞 Manual</span>`
            : `<span class="source-badge web">🌐 Website</span>`;

        return `
        <div class="order-card">
            <div class="order-card-top">
                <div>
                    <div class="order-card-id">Order ${o.order_id} ${sourceBadge}</div>
                    <div class="order-card-cust">👤 ${o.customer_name || o.customer_id}</div>
                </div>
                <div style="text-align:right">
                    <div class="order-total-amt">Rs. ${o.total.toLocaleString()}</div>
                    <div class="order-card-date">${date}</div>
                </div>
            </div>
            <div class="order-card-items">${itemLines}</div>
            ${o.customer_reply ? `<div class="customer-reply-note"><strong>Customer approved</strong><span>${escapeHtml(o.customer_reply)}</span></div>` : ""}
            <div class="order-card-footer" style="font-size:.82rem;color:var(--muted)">
                <span>Subtotal: Rs. ${o.subtotal.toLocaleString()} &nbsp;|&nbsp; Discount: Rs. ${o.discount.toLocaleString()} &nbsp;|&nbsp; Delivery: Rs. ${(o.delivery_fee || 0).toLocaleString()}</span>
                <span class="status-badge ${o.status}">${o.status}</span>
            </div>
            <div class="order-review-update">
                <label for="order-note-${o.order_id}">Customer update / material review</label>
                <textarea id="order-note-${o.order_id}" class="order-note-input" data-order-id="${o.order_id}" rows="2" maxlength="1000" placeholder="Example: Gold ribbon is unavailable. We can use champagne ribbon instead.">${escapeHtml(o.admin_note)}</textarea>
                <div class="order-card-footer">
                <select class="order-status-select" data-order-id="${o.order_id}">
                    <option ${o.status === 'Pending' ? 'selected' : ''}>Pending</option>
                    <option ${o.status === 'Pending Review' ? 'selected' : ''}>Pending Review</option>
                    <option ${o.status === 'Needs Customer Reply' ? 'selected' : ''}>Needs Customer Reply</option>
                    <option ${o.status === 'Processing' ? 'selected' : ''}>Processing</option>
                    <option ${o.status === 'Delivered' ? 'selected' : ''}>Delivered</option>
                    <option ${o.status === 'Cancelled' ? 'selected' : ''}>Cancelled</option>
                </select>
                <button class="action-btn edit" onclick="saveOrderReview('${o.order_id}')">Save update</button>
                <button class="action-btn delete" onclick="confirmDeleteOrder('${o.order_id}')">🗑️ Delete</button>
                </div>
            </div>
        </div>`;
    }).join("");
}

// Update order status
async function saveOrderReview(orderId) {
    const status = document.querySelector(`.order-status-select[data-order-id="${orderId}"]`).value;
    const adminNote = document.querySelector(`.order-note-input[data-order-id="${orderId}"]`).value.trim();
    try {
        const updatedOrder = await apiFetch(`/orders/${orderId}/status`, {
            method: "PATCH",
            body: JSON.stringify({ status, admin_note: adminNote })
        });
        const orderIndex = allOrders.findIndex(order => order.order_id === orderId);
        if (orderIndex !== -1) allOrders[orderIndex] = updatedOrder;
        applyOrderFilters();
        toast(`Order ${orderId} → ${updatedOrder.status} ✅`);
    } catch (err) {
        toast("Error: " + err.message, "error");
    }
}

// Delete order
function confirmDeleteOrder(id) {
    showConfirm("Delete Order?", `Delete order "${id}"? Stock will be restored.`, async () => {
        try {
            await apiFetch(`/orders/${id}`, { method: "DELETE" });
            toast("Order deleted & stock restored 🗑️");
            loadOrders();
            loadProducts();
        } catch (err) {
            toast("Error: " + err.message, "error");
        }
    });
}

// Filter orders
function applyOrderFilters() {
    const q = document.getElementById("order-search").value.toLowerCase();
    const status = document.getElementById("order-status-filter").value;
    const filtered = allOrders.filter(o =>
        (!q || o.order_id.toLowerCase().includes(q) || (o.customer_name || "").toLowerCase().includes(q) || o.customer_id.toLowerCase().includes(q)) &&
        (!status || o.status === status)
    );
    renderOrders(filtered);
}

document.getElementById("order-search").addEventListener("input", applyOrderFilters);
document.getElementById("order-status-filter").addEventListener("change", applyOrderFilters);

// ============================================================
// UPLOAD
// ============================================================
["products", "customers"].forEach(type => {
    const zone = document.getElementById(`${type}-drop`);
    const input = document.getElementById(`${type}-file`);

    zone.addEventListener("click", () => input.click());
    zone.addEventListener("dragover", e => {
        e.preventDefault();
        zone.style.borderColor = "var(--pink)";
        zone.style.background = "var(--pink-light)";
    });
    zone.addEventListener("dragleave", () => {
        zone.style.borderColor = "";
        zone.style.background = "";
    });
    zone.addEventListener("drop", e => {
        e.preventDefault();
        zone.style.borderColor = "";
        zone.style.background = "";
        const file = e.dataTransfer.files[0];
        if (file) {
            input.files = e.dataTransfer.files;
            zone.querySelector("span").textContent = "📄 " + file.name;
            zone.classList.add("has-file");
        }
    });

    input.addEventListener("change", () => {
        if (input.files[0]) {
            zone.querySelector("span").textContent = "📄 " + input.files[0].name;
            zone.classList.add("has-file");
        }
    });
});

async function uploadFile(type) {
    const input = document.getElementById(`${type}-file`);
    const result = document.getElementById(`${type}-upload-result`);

    if (!input.files[0]) {
        toast("Please select a file first", "error");
        return;
    }

    const fd = new FormData();
    fd.append("file", input.files[0]);

    try {
        const data = await fetch(`${API}/admin/upload/${type}`, { method: "POST", headers: authHeader(), body: fd })
            .then(r => r.json());

        result.classList.remove("hidden", "error", "success");
        if (data.errors && data.errors.length > 0) {
            result.classList.add("error");
            result.innerHTML =
                `<strong>⚠️ Upload done with issues</strong><br>Added: ${data.added} | Updated: ${data.updated} | Skipped: ${data.skipped}<br><small>${data.errors.join("<br>")}</small>`;
        } else {
            result.classList.add("success");
            result.innerHTML =
                `✅ <strong>Upload successful!</strong><br>Added: ${data.added} | Updated: ${data.updated} | Skipped: ${data.skipped}`;
        }
        toast(`${type} uploaded! Added: ${data.added}, Updated: ${data.updated}`);

        if (type === 'products') loadProducts();
        if (type === 'customers') loadCustomers();

    } catch (err) {
        result.classList.remove("hidden", "success");
        result.classList.add("error");
        result.textContent = "❌ Error: " + err.message;
        toast("Upload failed: " + err.message, "error");
    }
}

// ============================================================
// SETTINGS - Data Management
// ============================================================
async function exportData() {
    try {
        const [products, customers, orders, reviews] = await Promise.all([
            apiFetch("/products/"),
            apiFetch("/customers/"),
            apiFetch("/orders/"),
            apiFetch("/reviews/")
        ]);

        const data = { products, customers, orders, reviews, exportedAt: new Date().toISOString() };
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `uzfa_data_${new Date().toISOString().slice(0,10)}.json`;
        a.click();
        URL.revokeObjectURL(url);
        toast('Data exported successfully! 📤', 'success');
    } catch (err) {
        toast('Failed to export data: ' + err.message, 'error');
    }
}

function confirmReset() {
    showConfirm(
        "⚠️ Reset Database?",
        "This will delete ALL data. This action cannot be undone! Are you sure?",
        async () => {
            try {
                // Delete all products
                for (const p of allProducts) {
                    await apiFetch(`/products/${p.product_id}`, { method: "DELETE" });
                }
                // Delete all customers
                for (const c of allCustomers) {
                    await apiFetch(`/customers/${c.customer_id}`, { method: "DELETE" });
                }
                // Delete all orders
                for (const o of allOrders) {
                    await apiFetch(`/orders/${o.order_id}`, { method: "DELETE" });
                }
                toast('Database reset successfully! 🔄', 'success');
                loadDashboard();
                loadProducts();
                loadCustomers();
                loadOrders();
            } catch (err) {
                toast('Failed to reset database: ' + err.message, 'error');
            }
        }
    );
}

// ============================================================
// KEYBOARD SHORTCUTS
// ============================================================
document.addEventListener("keydown", (e) => {
    // Ctrl+D for Dashboard
    if ((e.ctrlKey || e.metaKey) && e.key === 'd') {
        e.preventDefault();
        document.querySelector('[data-tab="dashboard"]').click();
    }
    // Ctrl+P for Products
    if ((e.ctrlKey || e.metaKey) && e.key === 'p') {
        e.preventDefault();
        document.querySelector('[data-tab="products"]').click();
    }
    // Ctrl+O for Orders
    if ((e.ctrlKey || e.metaKey) && e.key === 'o') {
        e.preventDefault();
        document.querySelector('[data-tab="orders"]').click();
    }
    // Escape closes modals
    if (e.key === "Escape") {
        document.querySelectorAll('.modal-overlay:not(.hidden)').forEach(modal => {
            const id = modal.id;
            if (id === 'confirm-modal') {
                closeConfirmModal();
            } else {
                closeModal(id);
            }
        });
    }
});

// ============================================================
// INIT
// ============================================================
// Dashboard now loads after a successful login (see showApp() above).

// ============================================================
// AI ASSISTANT WIDGET
// ============================================================
let agentHistory = [];       // {role: "user"|"model", text: string}
let agentBusy = false;
let agentPendingConfirm = false;

function toggleAgentPanel() {
    document.getElementById("agent-panel").classList.toggle("hidden");
    if (!document.getElementById("agent-panel").classList.contains("hidden")) {
        document.getElementById("agent-input").focus();
    }
}

function resetAgentChat() {
    agentHistory = [];
    agentPendingConfirm = false;
    document.getElementById("agent-confirm-row").classList.add("hidden");
    document.getElementById("agent-messages").innerHTML = `
        <div class="agent-msg agent-msg-model">
            Hi! Ask me to check stock, create/update products, manage orders or customers, or pull a quick report.
        </div>`;
}

async function refreshAdminAfterAgent() {
    await loadDashboard();
    renderProducts(getFilteredProducts());
    renderCategoryCounts();

    const customerQuery = document.getElementById("customer-search").value.toLowerCase();
    const visibleCustomers = allCustomers.filter(customer =>
        customer.customer_id.toLowerCase().includes(customerQuery) ||
        customer.customer_name.toLowerCase().includes(customerQuery) ||
        (customer.email || "").toLowerCase().includes(customerQuery)
    );
    renderCustomers(visibleCustomers);
    applyOrderFilters();
    populateCustomerSelect();
}

function agentAppendMessage(role, text) {
    const wrap = document.getElementById("agent-messages");
    const div = document.createElement("div");
    div.className = `agent-msg agent-msg-${role}`;
    div.textContent = text;
    wrap.appendChild(div);
    wrap.scrollTop = wrap.scrollHeight;
}

function agentAppendTyping() {
    const wrap = document.getElementById("agent-messages");
    const div = document.createElement("div");
    div.className = "agent-msg agent-msg-model agent-typing";
    div.id = "agent-typing-indicator";
    div.textContent = "…";
    wrap.appendChild(div);
    wrap.scrollTop = wrap.scrollHeight;
}

function agentRemoveTyping() {
    document.getElementById("agent-typing-indicator")?.remove();
}

async function agentSend(text) {
    if (agentBusy || !text.trim()) return;
    agentBusy = true;
    document.getElementById("agent-send-btn").disabled = true;
    document.getElementById("agent-confirm-row").classList.add("hidden");
    agentPendingConfirm = false;

    agentAppendMessage("user", text);
    agentAppendTyping();

    try {
        const res = await fetch(`${API}/agent/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json", ...authHeader() },
            body: JSON.stringify({ message: text, history: agentHistory })
        });

        agentRemoveTyping();

        if (res.status === 401) {
            agentAppendMessage("model", "Your session expired — please log in again.");
            logout();
            return;
        }

        const data = await res.json();
        if (!res.ok) {
            agentAppendMessage("model", `⚠️ ${data.detail || "Something went wrong."}`);
            return;
        }

        agentHistory.push({ role: "user", text });
        agentHistory.push({ role: "model", text: data.reply });
        agentAppendMessage("model", data.reply);

        if (data.requires_confirmation) {
            agentPendingConfirm = true;
            document.getElementById("agent-confirm-row").classList.remove("hidden");
        } else {
            await refreshAdminAfterAgent();
        }
    } catch (err) {
        agentRemoveTyping();
        agentAppendMessage("model", "⚠️ Couldn't reach the assistant. Is the server running?");
    } finally {
        agentBusy = false;
        document.getElementById("agent-send-btn").disabled = false;
    }
}

function submitAgentMessage(e) {
    e.preventDefault();
    const input = document.getElementById("agent-input");
    const text = input.value.trim();
    if (!text) return false;
    input.value = "";
    agentSend(text);
    return false;
}

function agentConfirm(yes) {
    document.getElementById("agent-confirm-row").classList.add("hidden");
    agentPendingConfirm = false;
    if (yes) {
        agentSend("Yes, please proceed.");
    } else {
        agentHistory.push({ role: "user", text: "No, cancel that." });
        agentHistory.push({ role: "model", text: "Okay, cancelled — nothing was changed." });
        agentAppendMessage("user", "No, cancel that.");
        agentAppendMessage("model", "Okay, cancelled — nothing was changed.");
    }
}