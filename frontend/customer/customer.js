/* ============================================================
   UZFA CREATIONS — CUSTOMER SHOP JS (Enhanced)
   ============================================================ */

const API = "http://127.0.0.1:8000";

// ── Cart State ─────────────────────────────────────────────
let cart = JSON.parse(localStorage.getItem("uzfa_cart") || "[]");
let allProducts = [];
let exchangeRate = null;
let savedCustomerId = localStorage.getItem("uzfa_customer_id") || "";
let customizationProduct = null;

function rememberCustomerId(customerId) {
    savedCustomerId = customerId;
    localStorage.setItem("uzfa_customer_id", customerId);
    fillSavedCustomerId();
}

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
                    ${getUSDPrice(item.price * item.qty) ? `<div class="cart-item-usd">≈ $${getUSDPrice(item.price * item.qty)} USD</div>` : ""}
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
    const cartUsdTotal = document.getElementById("cart-usd-total");
    if (cartUsdTotal) cartUsdTotal.textContent = getUSDPrice(total) ? `≈ $${getUSDPrice(total)} USD` : "";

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

function addToCartById(productId) {
    const product = allProducts.find(p => String(p.product_id) === String(productId));
    if (!product) {
        toast("Product not found", "error");
        return;
    }
    addToCart(product);
}

function openCustomization(productId) {
    const product = allProducts.find(p => String(p.product_id) === String(productId));
    if (!product) return;
    if (Number(product.quantity) <= 0) {
        toast("Out of stock!", "error");
        return;
    }
    customizationProduct = product;
    document.getElementById("customization-product-name").textContent = `Customize ${product.name}`;
    ["custom-color", "custom-name", "custom-message", "custom-notes"].forEach(id => {
        document.getElementById(id).value = "";
    });
    openModal("customization-modal");
}

function openProductDetails(productId) {
    const product = allProducts.find(p => String(p.product_id) === String(productId));
    if (!product) return;
    const images = product.image_urls?.length ? product.image_urls : (product.image_url ? [product.image_url] : []);
    const icon = categoryIcon(product.category);
    document.getElementById("product-detail-content").innerHTML = `
        <div class="product-detail-heading"><span class="section-kicker">${product.category}</span><h3>${product.name}</h3><p>${product.description || "Handcrafted with care for you."}</p></div>
        <div class="detail-gallery">
            ${images.length ? images.map(url => `<div class="detail-gallery-item"><img src="${API}${url}" alt="${product.name}" /><button type="button" class="btn-checkout-confirm" onclick="openCustomization('${product.product_id}')">Customize & Add to Cart</button></div>`).join("") : `<div class="detail-gallery-item detail-no-image"><span>${icon}</span><button type="button" class="btn-checkout-confirm" onclick="openCustomization('${product.product_id}')">Customize & Add to Cart</button></div>`}
        </div>
        <div class="product-detail-meta"><strong>Rs. ${product.price.toLocaleString()}</strong><span>${product.quantity > 0 ? `${product.quantity} available` : "Out of stock"}</span></div>
    `;
    openModal("product-detail-modal");
}

function addCustomizedToCart(skipCustomization) {
    if (!customizationProduct) return;
    const customization = skipCustomization ? "" : [
        ["Colour", document.getElementById("custom-color").value.trim()],
        ["Name/initials", document.getElementById("custom-name").value.trim()],
        ["Message", document.getElementById("custom-message").value.trim()],
        ["Instructions", document.getElementById("custom-notes").value.trim()]
    ].filter(([, value]) => value).map(([label, value]) => `${label}: ${value}`).join(" | ");
    addToCart(customizationProduct, customization);
    closeModal("customization-modal");
    customizationProduct = null;
}

function addToCart(product, customization = "") {
    const availableQuantity = Number(product.quantity) || 0;
    if (availableQuantity <= 0) {
        toast("Out of stock!", "error");
        return;
    }

    const existing = cart.find(i => i.product_id === product.product_id && i.customization === customization);
    if (existing) {
        if (existing.qty >= availableQuantity) {
            toast("Max stock reached!", "error");
            return;
        }
        existing.qty++;
    } else {
        cart.push({
            product_id: product.product_id,
            name: product.name,
            price: product.price,
            category: product.category,
            qty: 1,
            customization
        });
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
    document.getElementById("checkout-customer-id").value = savedCustomerId;

    // Preview items
    const { subtotal, discount, total } = calcTotals();

    document.getElementById("checkout-preview").innerHTML =
        cart.map(i => `
            <div class="checkout-item-line">
                <span>${i.name} × ${i.qty}</span>
                <span class="checkout-item-prices"><strong>Rs. ${(i.price * i.qty).toLocaleString()}</strong>${getUSDPrice(i.price * i.qty) ? `<small>≈ $${getUSDPrice(i.price * i.qty)} USD</small>` : ""}</span>
                ${i.customization ? `<span style="color:var(--muted);font-size:.75rem">(${i.customization})</span>` : ""}
            </div>
        `).join("");

    document.getElementById("checkout-total-box").innerHTML = `
        <div class="checkout-total-row"><span>Subtotal</span><span>Rs. ${subtotal.toLocaleString("en-PK",{maximumFractionDigits:0})}</span></div>
        ${getUSDPrice(subtotal) ? `<div class="checkout-usd-row">≈ $${getUSDPrice(subtotal)} USD</div>` : ""}
        ${discount > 0 ? `<div class="checkout-total-row"><span>🎉 Discount</span><span style="color:var(--gold)">− Rs. ${discount.toLocaleString("en-PK",{maximumFractionDigits:0})}</span></div>` : ""}
        <div class="checkout-total-row grand"><span>Total</span><span>Rs. ${total.toLocaleString("en-PK",{maximumFractionDigits:0})}</span></div>
        ${getUSDPrice(total) ? `<div class="checkout-usd-row grand-usd">≈ $${getUSDPrice(total)} USD</div>` : ""}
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

// ============================================================
// SELF-SERVICE CUSTOMER REGISTRATION
// ============================================================
function generateCustomerId() {
    // Timestamp-based ID (e.g. "C482913") — the backend still rejects
    // exact collisions, and the submit handler retries with a fresh
    // one if that ever happens.
    return "C" + Date.now().toString().slice(-6);
}

function openRegisterModal() {
    document.getElementById("register-form").reset();
    closeCheckout();
    openModal("register-modal");
}

function closeRegisterModal() {
    closeModal("register-modal");
}

document.getElementById("register-form").addEventListener("submit", async e => {
    e.preventDefault();

    const name = document.getElementById("reg-name").value.trim();
    if (!name) {
        toast("Please enter your name", "error");
        return;
    }

    const email = document.getElementById("reg-email").value.trim();
    const phone = document.getElementById("reg-phone").value.trim();
    const address = document.getElementById("reg-address").value.trim();
    let verifiedAddress = address;

    if (address) {
        const cityInfo = await verifyCustomerCity(address);
        if (cityInfo) {
            verifiedAddress = `${cityInfo.name}, ${cityInfo.country}`;
            toast(`Location verified: ${verifiedAddress}`, "success");
        } else {
            toast("Location could not be verified; saving your address as entered.", "info");
        }
    }

    const submitBtn = e.target.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    submitBtn.textContent = "Creating...";

    let newId = null;
    let lastError = null;

    // Try a couple of times in the rare case of an ID collision
    for (let attempt = 0; attempt < 3 && !newId; attempt++) {
        const candidateId = generateCustomerId() + (attempt > 0 ? attempt : "");
        try {
            const res = await fetch(`${API}/customers/`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    customer_id: candidateId,
                    customer_name: name,
                    email: email || null,
                    phone: phone || null,
                    address: verifiedAddress || null
                })
            });

            if (res.ok) {
                newId = candidateId;
            } else {
                const err = await res.json();
                lastError = err.detail || "Registration failed";
                // Only retry on an ID collision; any other error, stop immediately
                if (!(res.status === 400 && /already exists/i.test(lastError))) {
                    break;
                }
            }
        } catch (err) {
            lastError = err.message;
            break;
        }
    }

    submitBtn.disabled = false;
    submitBtn.textContent = "Create Account";

    if (!newId) {
        toast("Could not create account: " + (lastError || "Unknown error"), "error");
        return;
    }

    closeRegisterModal();
    rememberCustomerId(newId);
    toast("🎉 Account created! Your ID has been saved automatically.", "success");

    const reviewId = document.getElementById("review-customer-id");
    if (reviewId) reviewId.value = newId;

    // Auto-fill the checkout form and reopen it so they can continue their order
    if (cart.length > 0) {
        openCheckout();
        document.getElementById("checkout-customer-id").value = newId;
    } else {
        // Show them their ID clearly even if the cart is empty
        alert(`Account ready! Your Customer ID is ${newId} and will be remembered automatically.`);
    }
});

async function verifyCustomerCity(cityName) {
    try {
        const response = await fetch(
            `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(cityName)}&count=1`
        );
        if (!response.ok) return null;
        const data = await response.json();
        if (!data.results || data.results.length === 0) return null;
        return { name: data.results[0].name, country: data.results[0].country };
    } catch {
        return null;
    }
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
    const minPrice = Number(document.getElementById("shop-min-price").value) || 0;
    const maxInput = document.getElementById("shop-max-price").value;
    const maxPrice = maxInput === "" ? Infinity : Number(maxInput);
    return allProducts.filter(p =>
        (!activeCategory || p.category === activeCategory) &&
        (!q || p.name.toLowerCase().includes(q) ||
            (p.description || "").toLowerCase().includes(q) ||
            p.category.toLowerCase().includes(q)) &&
        p.price >= minPrice && p.price <= maxPrice
    );
}

document.getElementById("shop-search").addEventListener("input", () => {
    renderProducts(applyFilters());
});

["shop-min-price", "shop-max-price"].forEach(id => {
    document.getElementById(id).addEventListener("input", () => renderProducts(applyFilters()));
});

function clearPriceFilter() {
    document.getElementById("shop-min-price").value = "";
    document.getElementById("shop-max-price").value = "";
    renderProducts(applyFilters());
}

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
        const inStock = Number(p.quantity) > 0;
        const usdPrice = getUSDPrice(p.price);
        // Pass only the product_id through the onclick attribute and look the
        // full product up from allProducts — embedding JSON.stringify(p) directly
        // inside a double-quoted onclick="..." attribute breaks the HTML the
        // moment it hits the first `"` inside the JSON (every product, every time).
        const pid = p.product_id;

        return `
        <div class="product-card" style="animation-delay:${index * 0.05}s" onclick="openProductDetails('${pid}')">
            <div class="product-card-img">
                ${(p.image_urls?.[0] || p.image_url) ? `<img class="product-image" src="${API}${p.image_urls?.[0] || p.image_url}" alt="${p.name}" />` : `<span>${icon}</span>`}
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
                        ? `<button class="add-to-cart-btn" onclick="event.stopPropagation();openCustomization('${pid}')">Customize + Cart</button>`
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

async function loadReviews() {
    const list = document.getElementById("reviews-list");
    if (!list) return;
    try {
        const response = await fetch(`${API}/reviews/`);
        if (!response.ok) throw new Error("Could not load reviews");
        const reviews = await response.json();
        if (reviews.length === 0) return;

        const average = reviews.reduce((sum, review) => sum + review.rating, 0) / reviews.length;
        document.getElementById("reviews-average").textContent = average.toFixed(1);
        document.getElementById("reviews-count").textContent = `${reviews.length} customer review${reviews.length === 1 ? "" : "s"}`;
        list.innerHTML = reviews.slice(0, 3).map(review => `
            <article class="review-card">
                <div class="stars" aria-label="${review.rating} out of 5 stars">${"★".repeat(review.rating)}${"☆".repeat(5 - review.rating)}</div>
                <p>${escapeHtml(review.comment)}</p>
                <strong>${escapeHtml(review.customer_name)}</strong><span>Verified customer</span>
            </article>
        `).join("");
    } catch (error) {
        console.error(error);
    }
}

function escapeHtml(value) {
    const element = document.createElement("div");
    element.textContent = value;
    return element.innerHTML;
}

document.getElementById("review-form")?.addEventListener("submit", async event => {
    event.preventDefault();
    const message = document.getElementById("review-message");
    const button = event.target.querySelector("button[type='submit']");
    button.disabled = true;
    message.textContent = "Publishing...";
    try {
        const response = await fetch(`${API}/reviews/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                customer_id: document.getElementById("review-customer-id").value.trim(),
                rating: Number(document.getElementById("review-rating").value),
                comment: document.getElementById("review-comment").value.trim()
            })
        });
        const result = await response.json();
        if (!response.ok) throw new Error(result.detail || "Could not publish review");
        event.target.reset();
        message.textContent = "Thank you! Your review is now live.";
        await loadReviews();
    } catch (error) {
        message.textContent = error.message;
    } finally {
        button.disabled = false;
    }
});

document.getElementById("lookup-form")?.addEventListener("submit", async event => {
    event.preventDefault();
    const message = document.getElementById("lookup-message");
    const button = event.target.querySelector("button[type='submit']");
    const phone = document.getElementById("lookup-phone").value.trim();
    const email = document.getElementById("lookup-email").value.trim();
    if (!phone && !email) {
        message.textContent = "Please enter either your phone or email.";
        return;
    }
    button.disabled = true;
    message.textContent = "Searching...";
    try {
        const params = new URLSearchParams();
        if (phone) params.set("phone", phone);
        if (email) params.set("email", email);
        const response = await fetch(`${API}/customers/lookup?${params}`);
        const result = await response.json();
        if (!response.ok) throw new Error(result.detail || "Customer not found");
        rememberCustomerId(result.customer_id);
        message.textContent = `Welcome ${result.customer_name}! ID ${result.customer_id} has been filled in.`;
        setTimeout(() => closeModal("lookup-modal"), 1400);
    } catch (error) {
        message.textContent = error.message;
    } finally {
        button.disabled = false;
    }
});

function fillSavedCustomerId() {
    const checkoutId = document.getElementById("checkout-customer-id");
    const reviewId = document.getElementById("review-customer-id");
    if (checkoutId) checkoutId.value = savedCustomerId;
    if (reviewId) reviewId.value = savedCustomerId;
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
loadReviews();
fillSavedCustomerId();
updateCartCount();

// Show floating cart if there are items
if (cart.length > 0) {
    document.getElementById('floating-cart').classList.add('visible');
}