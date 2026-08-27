/* ============================================================
   UZFA CREATIONS — CUSTOMER SHOP JS (Enhanced)
   ============================================================ */

const API = "http://127.0.0.1:8000";

// ── Cart State ─────────────────────────────────────────────
let cart = JSON.parse(localStorage.getItem("uzfa_cart") || "[]");
let allProducts = [];
let exchangeRate = null;

// ============================================================
// SCROLL PROGRESS
// ============================================================
window.addEventListener('scroll', () => {
    const scrollTop = window.scrollY;
    const docHeight = document.documentElement.scrollHeight - window.innerHeight;
    const progress = (scrollTop / docHeight) * 100;
    document.getElementById('scroll-progress').style.width = progress + '%';
});

// ============================================================
// FLOATING CART VISIBILITY
// ============================================================
window.addEventListener('scroll', () => {
    const cartBtn = document.getElementById('floating-cart');
    if (window.scrollY > 400) {
        cartBtn.classList.add('visible');
    } else {
        cartBtn.classList.remove('visible');
    }
});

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
        el.style.transform = 'translateX(100px)';
        setTimeout(() => el.remove(), 400);
    }, 3000);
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

// ============================================================
// CART SIDEBAR
// ============================================================
function toggleCart() {
    const sidebar = document.getElementById("cart-sidebar");
    const overlay = document.getElementById("cart-overlay");
    const isOpen = sidebar.classList.contains("open");

    if (isOpen) {
        sidebar.classList.remove("open");
        overlay.classList.add("hidden");
        document.body.style.overflow = '';
    } else {
        sidebar.classList.add("open");
        overlay.classList.remove("hidden");
        document.body.style.overflow = 'hidden';
        renderCart();
    }
}

function saveCart() {
    localStorage.setItem("uzfa_cart", JSON.stringify(cart));
    updateCartCount();
}

function updateCartCount() {
    const count = cart.reduce((s, i) => s + i.qty, 0);
    document.getElementById("cart-count").textContent = count;
    document.getElementById("floating-cart-count").textContent = count;
}

function calcTotals() {
    const subtotal = cart.reduce((s, i) => s + i.price * i.qty, 0);
    let discount = 0;
    if (subtotal > 5000) discount = subtotal * 0.10;
    else if (subtotal >= 2000) discount = subtotal * 0.05;
    return { subtotal, discount, total: subtotal - discount };
}

function renderCart() {
    const container = document.getElementById("cart-items-list");
    const { subtotal, discount, total } = calcTotals();

    if (cart.length === 0) {
        container.innerHTML =
            `<div class="cart-empty">Your cart is empty 🛍️<br><small>Add some products to get started!</small></div>`;
    } else {
        container.innerHTML = cart.map((item, idx) => `
            <div class="cart-item">
                <div class="cart-item-icon">${categoryIcon(item.category)}</div>
                <div class="cart-item-info">
                    <div class="cart-item-name">${item.name}</div>
                    <div class="cart-item-price">Rs. ${(item.price * item.qty).toLocaleString()}</div>
                    ${item.customization ? `<div style="font-size:.75rem;color:var(--muted)">✏️ ${item.customization}</div>` : ""}
                </div>
                <div class="cart-item-controls">
                    <button class="qty-btn" onclick="changeQty(${idx}, -1)">−</button>
                    <span class="cart-item-qty">${item.qty}</span>
                    <button class="qty-btn" onclick="changeQty(${idx}, 1)">+</button>
                    <button class="remove-item-btn" onclick="removeFromCart(${idx})">✕</button>
                </div>
            </div>
        `).join("");
    }

    document.getElementById("cart-subtotal").textContent =
        "Rs. " + subtotal.toLocaleString("en-PK", { maximumFractionDigits: 0 });
    document.getElementById("cart-total").textContent =
        "Rs. " + total.toLocaleString("en-PK", { maximumFractionDigits: 0 });

    const discRow = document.getElementById("discount-row");
    if (discount > 0) {
        discRow.style.display = "flex";
        document.getElementById("cart-discount").textContent =
            "− Rs. " + discount.toLocaleString("en-PK", { maximumFractionDigits: 0 });
    } else {
        discRow.style.display = "none";
    }
}

function changeQty(idx, delta) {
    const item = cart[idx];
    const product = allProducts.find(p => p.product_id === item.product_id);
    const maxQty = product ? product.quantity : 99;

    cart[idx].qty = Math.max(1, Math.min(maxQty, cart[idx].qty + delta));
    saveCart();
    renderCart();
}

function removeFromCart(idx) {
    const name = cart[idx].name;
    cart.splice(idx, 1);
    saveCart();
    renderCart();
    toast(`${name} removed from cart`);
}

function addToCart(product) {
    if (product.quantity === 0) {
        toast("Out of stock!", "error");
        return;
    }

    const existing = cart.find(i => i.product_id === product.product_id);
    if (existing) {
        if (existing.qty >= product.quantity) {
            toast("Max stock reached!", "error");
            return;
        }
        existing.qty++;
    } else {
        // Show customization modal for products that support it
        if (product.category.toLowerCase().includes('keychain') ||
            product.category.toLowerCase().includes('bouquet')) {
            const custom = prompt(`Enter customization for "${product.name}":\n(e.g., letter, color, message)`);
            cart.push({
                product_id: product.product_id,
                name: product.name,
                price: product.price,
                category: product.category,
                qty: 1,
                customization: custom || ""
            });
        } else {
            cart.push({
                product_id: product.product_id,
                name: product.name,
                price: product.price,
                category: product.category,
                qty: 1,
                customization: ""
            });
        }
    }

    saveCart();
    updateCartCount();
    // Show floating cart button
    document.getElementById('floating-cart').classList.add('visible');
    toast(`${product.name} added to cart! 🛒`);
}

// ============================================================
// EXCHANGE RATE API
// ============================================================
async function fetchExchangeRate() {
    try {
        const response = await fetch('https://api.exchangerate-api.com/v4/latest/USD');
        const data = await response.json();
        exchangeRate = data.rates.PKR;
    } catch {
        exchangeRate = null;
    }
}

function getUSDPrice(pkrPrice) {
    if (exchangeRate && pkrPrice > 0) {
        return (pkrPrice / exchangeRate).toFixed(2);
    }
    return null;
}

// ============================================================
// CHECKOUT
// ============================================================
function openCheckout() {
    if (cart.length === 0) {
        toast("Your cart is empty!", "error");
        return;
    }

    // Generate auto order ID
    document.getElementById("checkout-order-id").value =
        "O" + Date.now().toString().slice(-4);
    document.getElementById("checkout-order-id").placeholder =
        "Auto: O" + Date.now().toString().slice(-4);

    // Preview items
    const { subtotal, discount, total } = calcTotals();

    document.getElementById("checkout-preview").innerHTML =
        cart.map(i => `
            <div class="checkout-item-line">
                <span>${i.name} × ${i.qty}</span>
                <strong>Rs. ${(i.price * i.qty).toLocaleString()}</strong>
                ${i.customization ? `<span style="color:var(--muted);font-size:.75rem">(${i.customization})</span>` : ""}
            </div>
        `).join("");

    document.getElementById("checkout-total-box").innerHTML = `
        <div class="checkout-total-row"><span>Subtotal</span><span>Rs. ${subtotal.toLocaleString("en-PK",{maximumFractionDigits:0})}</span></div>
        ${discount > 0 ? `<div class="checkout-total-row"><span>🎉 Discount</span><span style="color:var(--gold)">− Rs. ${discount.toLocaleString("en-PK",{maximumFractionDigits:0})}</span></div>` : ""}
        <div class="checkout-total-row grand"><span>Total</span><span>Rs. ${total.toLocaleString("en-PK",{maximumFractionDigits:0})}</span></div>
    `;

    closeCheckout_sidebar();
    openModal("checkout-modal");
}

function closeCheckout() {
    closeModal("checkout-modal");
}

function closeCheckout_sidebar() {
    document.getElementById("cart-sidebar").classList.remove("open");
    document.getElementById("cart-overlay").classList.add("hidden");
    document.body.style.overflow = '';
}

function showRegisterHint() {
    toast("Please visit the admin panel to register first, then use your Customer ID here.", "info");
}

// Submit checkout
document.getElementById("checkout-form").addEventListener("submit", async e => {
    e.preventDefault();

    const customerId = document.getElementById("checkout-customer-id").value.trim();
    const orderId = document.getElementById("checkout-order-id").value.trim() ||
        "O" + Date.now().toString().slice(-4);

    if (!customerId) {
        toast("Please enter your Customer ID", "error");
        return;
    }

    const items = cart.map(i => ({
        product_id: i.product_id,
        quantity: i.qty,
        customization: i.customization || null
    }));

    const body = { order_id: orderId, customer_id: customerId, items };

    try {
        const result = await fetch(`${API}/orders/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body)
        });

        if (!result.ok) {
            const err = await result.json();
            toast("Order failed: " + (err.detail || "Unknown error"), "error");
            return;
        }

        const order = await result.json();
        cart = [];
        saveCart();
        renderCart();
        closeCheckout();
        loadProducts();

        toast(`🎉 Order ${order.order_id} placed! Total: Rs. ${order.total.toLocaleString()}`);

        // Auto-fill track
        setTimeout(() => {
            document.getElementById("track-order-id").value = order.order_id;
            openModal("track-modal");
            trackOrder();
        }, 1000);

    } catch (err) {
        toast("Connection error: " + err.message, "error");
    }
});

// ============================================================
// ORDER TRACKING
// ============================================================
async function trackOrder() {
    const orderId = document.getElementById("track-order-id").value.trim();
    const resultEl = document.getElementById("track-result");

    if (!orderId) {
        toast("Enter an Order ID", "error");
        return;
    }

    resultEl.classList.remove("hidden", "found", "nope");
    resultEl.innerHTML = `<div style="text-align:center"><div class="spinner"></div></div>`;

    try {
        const res = await fetch(`${API}/orders/${orderId}`);
        if (!res.ok) throw new Error("Not found");

        const order = await res.json();
        const date = order.created_at ?
            new Date(order.created_at).toLocaleDateString("en-PK", { day: "numeric", month: "long", year: "numeric" }) :
            "";

        resultEl.classList.add("found");
        resultEl.innerHTML = `
            <div class="track-order-id">📦 Order ${order.order_id}</div>
            <div class="track-status-wrap">
                <span class="track-status-badge ${order.status}">${order.status}</span>
            </div>
            <div class="track-detail">👤 Customer: ${order.customer_name || order.customer_id}</div>
            ${date ? `<div class="track-detail">📅 Placed: ${date}</div>` : ""}
            <div class="track-detail">💰 Total: <strong>Rs. ${order.total.toLocaleString()}</strong></div>
            ${order.items ? `<div class="track-detail" style="margin-top:8px;font-size:.8rem">🛍️ ${order.items.length} items</div>` : ""}
        `;

    } catch {
        resultEl.classList.add("nope");
        resultEl.innerHTML =
            `<div style="color:#ef4444;font-weight:700">❌ Order "${orderId}" not found.</div>
             <div style="font-size:.8rem;color:var(--muted);margin-top:4px">Please check the order ID and try again.</div>`;
    }
}

// Enter key for tracking
document.getElementById("track-order-id").addEventListener("keydown", (e) => {
    if (e.key === "Enter") trackOrder();
});

// ============================================================
// PRODUCTS
// ============================================================
function categoryIcon(cat) {
    const icons = {
        "Fabric": "🧵",
        "Thread": "🪡",
        "Accessories": "💎",
        "Clothing": "👗",
        "Jewelry": "💍",
        "Bags": "👜",
        "Home Decor": "🏠",
        "Crafts": "✂️",
        "Gifts": "🎁",
        "Art": "🎨",
        "Flower Bouquet": "💐",
        "Ribbon Bouquet": "🎀",
        "Money Bouquet": "💰",
        "Jewellery Bouquet": "💎",
        "Snack Bouquet": "🍿",
        "Resin Art": "✨",
        "School Project": "📚"
    };
    if (!cat) return "🌸";
    const key = Object.keys(icons).find(k => cat.toLowerCase().includes(k.toLowerCase()));
    return icons[key] || "🌸";
}

let activeCategory = "";

async function loadProducts() {
    document.getElementById("shop-loading").style.display = "flex";
    document.getElementById("product-grid").classList.add("hidden");
    document.getElementById("shop-empty").classList.add("hidden");

    try {
        const res = await fetch(`${API}/products/`);
        if (!res.ok) throw new Error("Failed to fetch products");
        allProducts = await res.json();

        // Build category filters
        const cats = [...new Set(allProducts.map(p => p.category).filter(Boolean))];
        const filterContainer = document.getElementById("category-filters");

        filterContainer.innerHTML =
            `<button class="cat-btn active" data-cat="" onclick="filterByCategory(this, '')">✨ All</button>` +
            cats.map(c => `<button class="cat-btn" data-cat="${c}" onclick="filterByCategory(this, '${c}')">${categoryIcon(c)} ${c}</button>`).join("");

        // About stats
        document.getElementById("ab-products").textContent = allProducts.length;

        renderProducts(applyFilters());
        updateCartCount();

    } catch (err) {
        toast("Could not load products. Is the server running?", "error");
        console.error(err);
    } finally {
        document.getElementById("shop-loading").style.display = "none";
    }
}

function filterByCategory(btn, cat) {
    document.querySelectorAll(".cat-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");

    // Update slider position
    const wrapper = document.querySelector('.category-filters-wrapper');
    const slider = document.getElementById('filter-slider');
    const rect = btn.getBoundingClientRect();
    const wrapperRect = wrapper.getBoundingClientRect();
    slider.style.width = rect.width + 'px';
    slider.style.left = (rect.left - wrapperRect.left) + 'px';

    activeCategory = cat;
    renderProducts(applyFilters());
}

function applyFilters() {
    const q = document.getElementById("shop-search").value.toLowerCase();
    return allProducts.filter(p =>
        (!activeCategory || p.category === activeCategory) &&
        (!q || p.name.toLowerCase().includes(q) ||
            (p.description || "").toLowerCase().includes(q) ||
            p.category.toLowerCase().includes(q))
    );
}

document.getElementById("shop-search").addEventListener("input", () => {
    renderProducts(applyFilters());
});

function renderProducts(list) {
    const grid = document.getElementById("product-grid");
    const empty = document.getElementById("shop-empty");

    if (list.length === 0) {
        grid.classList.add("hidden");
        grid.innerHTML = "";
        empty.classList.remove("hidden");
        return;
    }

    empty.classList.add("hidden");
    grid.classList.remove("hidden");

    grid.innerHTML = list.map((p, index) => {
        const icon = categoryIcon(p.category);
        const inStock = p.quantity > 0;
        const usdPrice = getUSDPrice(p.price);
        const safeProduct = JSON.stringify(p).replace(/'/g, "&#39;");

        return `
        <div class="product-card" style="animation-delay:${index * 0.05}s" onclick="addToCart(${safeProduct})">
            <div class="product-card-img">
                <span>${icon}</span>
                ${!inStock ? '<div style="position:absolute;top:12px;right:12px;background:#ef4444;color:white;padding:4px 12px;border-radius:10px;font-size:.7rem;font-weight:700">OUT OF STOCK</div>' : ''}
            </div>
            <div class="product-card-body">
                <div class="product-card-cat">${p.category}</div>
                <div class="product-card-name">${p.name}</div>
                <div class="product-card-desc">${p.description || "Handcrafted with love 🌸"}</div>
                <div class="product-card-footer">
                    <div>
                        <div class="product-price">Rs. ${p.price.toLocaleString()}</div>
                        ${usdPrice ? `<span class="product-usd-price">≈ $${usdPrice} USD</span>` : ''}
                        <div class="product-stock-note">${inStock ? `${p.quantity} in stock` : "Out of stock"}</div>
                    </div>
                    ${inStock
                        ? `<button class="add-to-cart-btn" onclick="event.stopPropagation();addToCart(${safeProduct})">+ Cart</button>`
                        : `<span class="out-of-stock-label">Unavailable</span>`
                    }
                </div>
            </div>
        </div>`;
    }).join("");

    // Update slider on first render
    setTimeout(() => {
        const activeBtn = document.querySelector('.cat-btn.active');
        if (activeBtn) {
            const wrapper = document.querySelector('.category-filters-wrapper');
            const slider = document.getElementById('filter-slider');
            const rect = activeBtn.getBoundingClientRect();
            const wrapperRect = wrapper.getBoundingClientRect();
            slider.style.width = rect.width + 'px';
            slider.style.left = (rect.left - wrapperRect.left) + 'px';
        }
    }, 100);
}

// ============================================================
// ABOUT STATS
// ============================================================
async function loadAboutStats() {
    try {
        const [customers, orders] = await Promise.all([
            fetch(`${API}/customers/`).then(r => r.json()),
            fetch(`${API}/orders/`).then(r => r.json())
        ]);
        document.getElementById("ab-customers").textContent = customers.length + "+";
        document.getElementById("ab-orders").textContent = orders.length + "+";
    } catch {
        // Silently fail
    }
}

// ============================================================
// SCROLL HELPERS
// ============================================================
function scrollToShop() {
    document.getElementById("shop").scrollIntoView({ behavior: "smooth" });
}

// ============================================================
// HAMBURGER MENU
// ============================================================
document.getElementById("nav-ham").addEventListener("click", () => {
    const links = document.querySelector(".nav-links");
    if (links.style.display === "flex" && links.style.flexDirection === "column") {
        links.style.display = "none";
    } else {
        links.style.display = "flex";
        links.style.flexDirection = "column";
        links.style.position = "absolute";
        links.style.top = "72px";
        links.style.left = "0";
        links.style.right = "0";
        links.style.background = "white";
        links.style.padding = "24px";
        links.style.boxShadow = "0 4px 30px rgba(0,0,0,0.1)";
        links.style.borderRadius = "0 0 24px 24px";
        links.style.gap = "16px";
    }
});

// Close mobile menu on window resize
window.addEventListener('resize', () => {
    if (window.innerWidth > 600) {
        const links = document.querySelector(".nav-links");
        links.style.display = "flex";
        links.style.flexDirection = "row";
        links.style.position = "static";
        links.style.background = "transparent";
        links.style.padding = "0";
        links.style.boxShadow = "none";
        links.style.borderRadius = "0";
        links.style.gap = "28px";
    }
});

// ============================================================
// KEYBOARD SHORTCUTS
// ============================================================
document.addEventListener("keydown", (e) => {
    // Escape closes modals and cart
    if (e.key === "Escape") {
        const sidebar = document.getElementById("cart-sidebar");
        if (sidebar.classList.contains("open")) {
            toggleCart();
        }
        // Close any open modal
        document.querySelectorAll('.modal-overlay:not(.hidden)').forEach(modal => {
            const id = modal.id;
            closeModal(id);
        });
    }
    // Ctrl+K focuses search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        document.getElementById('shop-search').focus();
    }
});

// ============================================================
// INIT
// ============================================================
fetchExchangeRate();
loadProducts();
loadAboutStats();
updateCartCount();

// Show floating cart if there are items
if (cart.length > 0) {
    document.getElementById('floating-cart').classList.add('visible');
}