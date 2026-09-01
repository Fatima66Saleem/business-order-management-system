/* ============================================================
   UZFA CREATIONS — CUSTOMER SHOP JS (Enhanced)
   ============================================================ */

const API = "http://127.0.0.1:8000";
// Falls back to a placeholder icon when a product's stored image file is missing
function handleImageError(img, placeholderHtml) {
    img.outerHTML = placeholderHtml;
}
// ── Cart State ─────────────────────────────────────────────
let cart = JSON.parse(localStorage.getItem("uzfa_cart") || "[]");
let allProducts = [];
let exchangeRate = null;
let savedCustomerId = localStorage.getItem("uzfa_customer_id") || "";
let savedDeliveryCity = localStorage.getItem("uzfa_delivery_city") || "";
let savedDeliveryFee = Number(localStorage.getItem("uzfa_delivery_fee")) || 0;
let customizationProduct = null;

function rememberCustomerId(customerId) {
    savedCustomerId = customerId;
    localStorage.setItem("uzfa_customer_id", customerId);
    fillSavedCustomerId();
}

function rememberDelivery(city, fee) {
    savedDeliveryCity = city || "";
    savedDeliveryFee = Number(fee) || 0;
    localStorage.setItem("uzfa_delivery_city", savedDeliveryCity);
    localStorage.setItem("uzfa_delivery_fee", String(savedDeliveryFee));
}

// ============================================================
// ACCOUNT / LOGIN STATE
// ============================================================
function customerToken() {
    return localStorage.getItem("uzfa_token") || "";
}

function isLoggedIn() {
    return !!customerToken();
}

function authHeaderCustomer() {
    return isLoggedIn() ? { Authorization: `Bearer ${customerToken()}` } : {};
}

function rememberCustomerName(name) {
    localStorage.setItem("uzfa_customer_name", name || "");
}

function customerLogout() {
    localStorage.removeItem("uzfa_token");
    localStorage.removeItem("uzfa_customer_id");
    localStorage.removeItem("uzfa_customer_name");
    localStorage.removeItem("uzfa_delivery_city");
    localStorage.removeItem("uzfa_delivery_fee");
    savedCustomerId = "";
    savedDeliveryCity = "";
    savedDeliveryFee = 0;
    fillSavedCustomerId();
    updateAccountUI();
    toast("Logged out", "info");
}

function updateAccountUI() {
    const slot = document.getElementById("account-slot");
    if (!slot) return;
    if (isLoggedIn()) {
        const name = localStorage.getItem("uzfa_customer_name") || "Account";
        slot.innerHTML = `
            <span class="account-greeting">Hi, ${name.replace(/</g, "&lt;")}</span>
            <a href="#" onclick="openProfileModal(); return false;">My Profile</a>
            <a href="#" class="account-logout" onclick="customerLogout(); return false;">Log out</a>
        `;
    } else {
        slot.innerHTML = `
            <a href="#" onclick="openLoginModal(); return false;">Log in</a>
            <span class="account-sep">·</span>
            <a href="#" onclick="openRegisterModal(); return false;">Register</a>
        `;
    }
    agentUpdateGateUI();
}

function togglePasswordVisibility(inputId, button) {
    const input = document.getElementById(inputId);
    const showing = input.type === "text";
    input.type = showing ? "password" : "text";
    button.textContent = showing ? "Show" : "Hide";
}

function passwordStrength(password) {
    const checks = [password.length >= 8, /[a-z]/.test(password), /[A-Z]/.test(password), /\d/.test(password), /[^A-Za-z0-9]/.test(password)];
    return checks.filter(Boolean).length;
}

function missingPasswordRequirements(password) {
    const missing = [];
    if (password.length < 8) missing.push("8+ characters");
    if (!/[A-Z]/.test(password)) missing.push("an uppercase letter");
    if (!/[a-z]/.test(password)) missing.push("a lowercase letter");
    if (!/\d/.test(password)) missing.push("a number");
    if (!/[^A-Za-z0-9]/.test(password)) missing.push("a symbol");
    return missing;
}

document.getElementById("reg-password").addEventListener("input", event => {
    const score = passwordStrength(event.target.value);
    const message = document.getElementById("password-strength");
    if (!event.target.value) message.textContent = "Use 8+ characters with uppercase, lowercase, a number, and a symbol.";
    else if (score < 3) message.textContent = `Weak password: add ${missingPasswordRequirements(event.target.value).join(", ")}.`;
    else if (score < 5) message.textContent = `Almost strong: add ${missingPasswordRequirements(event.target.value).join(", ")}.`;
    else message.textContent = "Strong password.";
});

async function openProfileModal() {
    try {
        const response = await fetch(`${API}/auth/profile`, { headers: authHeaderCustomer() });
        if (!response.ok) throw new Error((await response.json()).detail || "Could not load profile");
        const profile = await response.json();
        document.getElementById("profile-customer-id").textContent = profile.customer_id;
        document.getElementById("profile-email").value = profile.email || "";
        document.getElementById("profile-name").value = profile.customer_name || "";
        document.getElementById("profile-phone").value = profile.phone || "";
        document.getElementById("profile-city").value = profile.city || "";
        document.getElementById("profile-delivery-address").value = profile.delivery_address || "";
        document.getElementById("profile-message").textContent = "";
        openModal("profile-modal");
    } catch (error) {
        toast(error.message, "error");
    }
}

document.getElementById("profile-form").addEventListener("submit", async event => {
    event.preventDefault();
    const message = document.getElementById("profile-message");
    const button = event.target.querySelector("button[type='submit']");
    button.disabled = true;
    message.textContent = "Saving...";
    try {
        const response = await fetch(`${API}/auth/profile`, {
            method: "PUT",
            headers: { "Content-Type": "application/json", ...authHeaderCustomer() },
            body: JSON.stringify({
                customer_name: document.getElementById("profile-name").value.trim(),
                phone: document.getElementById("profile-phone").value.trim() || null,
                address: document.getElementById("profile-city").value.trim(),
                delivery_address: document.getElementById("profile-delivery-address").value.trim()
            })
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Could not save profile");
        rememberCustomerName(data.customer_name);
        rememberDelivery(data.city, data.delivery_fee);
        updateAccountUI();
        message.textContent = "Profile saved. Your details will be used for future orders.";
        toast("Profile saved", "success");
    } catch (error) {
        message.textContent = error.message;
    } finally {
        button.disabled = false;
    }
});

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
// SCROLL-TRIGGERED REVEAL ANIMATIONS
// ============================================================
const revealObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('in-view');
            revealObserver.unobserve(entry.target);
        }
    });
}, { threshold: 0.15 });

document.querySelectorAll('.reveal, .reveal-stagger').forEach(el => revealObserver.observe(el));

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
    if (!document.querySelector(".modal-overlay:not(.hidden)")) {
        document.body.style.overflow = '';
    }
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
    const deliveryFee = cart.length && isLoggedIn() ? savedDeliveryFee : 0;
    return { subtotal, discount, deliveryFee, total: subtotal - discount + deliveryFee };
}

function renderCart() {
    const container = document.getElementById("cart-items-list");
    const { subtotal, discount, deliveryFee, total } = calcTotals();

    if (cart.length === 0) {
        container.innerHTML =
            `<div class="cart-empty">Your cart is empty 🛍️<br><small>Add some products to get started!</small></div>`;
    } else {
        container.innerHTML = cart.map((item, idx) => `
            <div class="cart-item">
                ${item.image_url ? `<img class="cart-item-image" src="${API}${item.image_url}" alt="${item.name}" onerror="handleImageError(this, '&lt;span class=&quot;cart-item-icon&quot;&gt;${categoryIcon(item.category)}&lt;/span&gt;')">` : `<span class="cart-item-icon">${categoryIcon(item.category)}</span>`}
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

    const deliveryRow = document.getElementById("delivery-row");
    if (deliveryRow) {
        deliveryRow.style.display = deliveryFee ? "flex" : "none";
        document.getElementById("cart-delivery").textContent = `Rs. ${deliveryFee.toLocaleString()}`;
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
    closeModal("product-detail-modal");
    openModal("customization-modal");
}

function openProductDetails(productId) {
    const product = allProducts.find(p => String(p.product_id) === String(productId));
    if (!product) return;
    const images = product.image_urls?.length ? product.image_urls : (product.image_url ? [product.image_url] : []);
    const icon = categoryIcon(product.category);
    const encodedProductId = encodeURIComponent(String(product.product_id));
    const productName = escapeHtml(product.name);
    const category = escapeHtml(product.category);
    const description = escapeHtml(product.description || "Handcrafted with care for you.");
    document.getElementById("product-detail-content").innerHTML = `
        <div class="product-detail-heading"><span class="section-kicker">${category}</span><h3>${productName}</h3><p>${description}</p></div>
        <div class="detail-gallery ${images.length === 1 ? "single-image" : ""}">
            ${images.length ? images.map(url => `<div class="detail-gallery-item"><img src="${API}${url}" alt="${productName}" onclick="openProductImage('${API}${url}')" /><button type="button" class="btn-checkout-confirm" onclick="openCustomization(decodeURIComponent('${encodedProductId}'))">Customize & Add to Cart</button></div>`).join("") : `<div class="detail-gallery-item detail-no-image"><span>${icon}</span><button type="button" class="btn-checkout-confirm" onclick="openCustomization(decodeURIComponent('${encodedProductId}'))">Customize & Add to Cart</button></div>`}
        </div>
        <div class="product-detail-meta"><strong>Rs. ${product.price.toLocaleString()}</strong><span>${product.quantity > 0 ? `${product.quantity} available` : "Out of stock"}</span></div>
    `;
    openModal("product-detail-modal");
}

function openProductImage(imageUrl) {
    document.getElementById("product-image-viewer").src = imageUrl;
    openModal("product-image-modal");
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
            image_url: product.image_urls?.[0] || product.image_url || "",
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

    if (!isLoggedIn()) {
        toast("Please log in to place your order", "error");
        openLoginModal();
        return;
    }

    // Generate auto order ID
    document.getElementById("checkout-order-id").value =
        "O" + Date.now().toString().slice(-4);
    document.getElementById("checkout-order-id").placeholder =
        "Auto: O" + Date.now().toString().slice(-4);
    document.getElementById("checkout-customer-id").value = savedCustomerId;

    // Preview items
    const { subtotal, discount, deliveryFee, total } = calcTotals();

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
        <div class="checkout-total-row"><span>🚚 Delivery${savedDeliveryCity ? ` (${savedDeliveryCity})` : ""}</span><span>Rs. ${deliveryFee.toLocaleString("en-PK",{maximumFractionDigits:0})}</span></div>
        <div class="checkout-total-row grand"><span>Total</span><span>Rs. ${total.toLocaleString("en-PK",{maximumFractionDigits:0})}</span></div>
        ${getUSDPrice(total) ? `<div class="checkout-usd-row grand-usd">≈ $${getUSDPrice(total)} USD</div>` : ""}
    `;

    const hasCustomization = cart.some(item => item.customization);
    document.getElementById("custom-order-notice").classList.toggle("hidden", !hasCustomization);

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

function openEmailVerification(email, purpose) {
    document.getElementById("verification-email").value = email;
    document.getElementById("verification-purpose").value = purpose;
    document.getElementById("verification-code").value = "";
    document.getElementById("verification-error").textContent = "";
    document.getElementById("verification-title").textContent = purpose === "signup" ? "Verify your email" : "Confirm your sign in";
    document.getElementById("verification-copy").textContent = `We sent a six-digit code to ${email}.`;
    openModal("email-verification-modal");
    document.getElementById("verification-code").focus();
}

function closeVerificationModal() {
    closeModal("email-verification-modal");
}

function finishCustomerLogin(data) {
    rememberAuthToken(data.access_token);
    rememberCustomerId(data.customer_id);
    rememberCustomerName(data.customer_name);
    rememberDelivery(data.city, data.delivery_fee);
    updateAccountUI();
    closeVerificationModal();
    toast(`Welcome, ${data.customer_name}! Your email is verified.`, "success");

    if (cart.length > 0) {
        openCheckout();
        document.getElementById("checkout-customer-id").value = data.customer_id;
    }
}

document.getElementById("register-form").addEventListener("submit", async e => {
    e.preventDefault();

    const name = document.getElementById("reg-name").value.trim();
    const email = document.getElementById("reg-email").value.trim();
    const password = document.getElementById("reg-password").value;
    if (!name || !email || !password) {
        toast("Please fill in name, email and password", "error");
        return;
    }
    if (passwordStrength(password) < 5) {
        toast(`Password needs ${missingPasswordRequirements(password).join(", ")}`, "error");
        return;
    }

    const phone = document.getElementById("reg-phone").value.trim();
    const address = document.getElementById("reg-address").value.trim();
    const deliveryAddress = document.getElementById("reg-delivery-address").value.trim();
    let verifiedAddress = address;

    if (deliveryAddress.length < 8) {
        toast("Please enter your complete delivery address", "error");
        return;
    }

    if (address) {
        const cityInfo = await verifyCustomerCity(address);
        if (cityInfo) {
            verifiedAddress = cityInfo.name;
            toast(`Location verified: ${verifiedAddress}`, "success");
        } else {
            toast("Location could not be verified; saving your address as entered.", "info");
        }
    }

    const submitBtn = e.target.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    submitBtn.textContent = "Creating...";

    let newId = null;
    let verificationEmail = "";
    let lastError = null;

    try {
        const res = await fetch(`${API}/auth/signup`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                customer_name: name,
                email,
                password,
                phone: phone || null,
                address: verifiedAddress || null,
                delivery_address: deliveryAddress
            })
        });
        const data = await res.json();
        if (!res.ok) {
            lastError = data.detail || "Registration failed";
        } else {
            verificationEmail = data.email;
        }
    } catch (err) {
        lastError = err.message;
    }

    submitBtn.disabled = false;
    submitBtn.textContent = "Create Account";

    if (verificationEmail) {
        closeRegisterModal();
        openEmailVerification(verificationEmail, "signup");
        return;
    }

    if (!newId) {
        toast("Could not create account: " + (lastError || "Unknown error"), "error");
        return;
    }

});

// ============================================================
// LOGIN (returning customers)
// ============================================================
function rememberAuthToken(token) {
    localStorage.setItem("uzfa_token", token);
}

function openLoginModal() {
    document.getElementById("customer-login-form").reset();
    document.getElementById("login-cust-error").textContent = "";
    closeCheckout();
    openModal("login-modal");
}

document.getElementById("customer-login-form").addEventListener("submit", async e => {
    e.preventDefault();
    const errorEl = document.getElementById("login-cust-error");
    errorEl.textContent = "";

    const email = document.getElementById("login-cust-email").value.trim();
    const password = document.getElementById("login-cust-password").value;

    try {
        const res = await fetch(`${API}/auth/login`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username: email, password })
        });
        const responseText = await res.text();
        let data;
        try {
            data = JSON.parse(responseText);
        } catch {
            throw new Error("The server could not complete sign in. Please try again shortly.");
        }
        if (!res.ok) throw new Error(data.detail || "Login failed");
        if (data.role !== "customer") throw new Error("This is not a customer account");
        if (!data.requires_verification) throw new Error("Verification code was not requested");
        closeModal("login-modal");
        openEmailVerification(data.email, "login");
    } catch (err) {
        errorEl.textContent = err.message;
    }
});

document.getElementById("email-verification-form").addEventListener("submit", async event => {
    event.preventDefault();
    const email = document.getElementById("verification-email").value;
    const purpose = document.getElementById("verification-purpose").value;
    const code = document.getElementById("verification-code").value.trim();
    const errorEl = document.getElementById("verification-error");
    const button = event.target.querySelector("button[type='submit']");
    errorEl.textContent = "";
    if (!/^\d{6}$/.test(code)) {
        errorEl.textContent = "Enter the six-digit code from your email.";
        return;
    }
    button.disabled = true;
    button.textContent = "Verifying...";
    try {
        const response = await fetch(`${API}/auth/${purpose}/verify`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, code })
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Verification failed");
        finishCustomerLogin(data);
    } catch (error) {
        errorEl.textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = "Verify & Continue";
    }
});

async function verifyCustomerCity(cityName) {
    try {
        const response = await fetch(
            `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(cityName)}&count=5&countryCode=PK`
        );
        if (!response.ok) return null;
        const data = await response.json();
        const pakistanCity = data.results?.find(result => result.country_code === "PK");
        if (!pakistanCity) return null;
        return { name: pakistanCity.name, country: pakistanCity.country };
    } catch {
        return null;
    }
}

// Submit checkout
document.getElementById("checkout-form").addEventListener("submit", async e => {
    e.preventDefault();

    if (!isLoggedIn()) {
        toast("Please log in to place your order", "error");
        openLoginModal();
        return;
    }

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

    const body = { order_id: orderId, customer_id: customerId, items, source: "web" };

    try {
        const result = await fetch(`${API}/orders/`, {
            method: "POST",
            headers: { "Content-Type": "application/json", ...authHeaderCustomer() },
            body: JSON.stringify(body)
        });

        if (result.status === 401) {
            customerLogout();
            toast("Your session expired — please log in again", "error");
            openLoginModal();
            return;
        }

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
        const res = await fetch(`${API}/orders/${orderId}`, { headers: authHeaderCustomer() });
        if (!res.ok) {
            const error = await res.json();
            throw new Error(error.detail || "Order not found");
        }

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
            ${order.customer_email ? `<div class="track-detail">✉️ Email: ${order.customer_email}</div>` : ""}
            ${order.customer_phone ? `<div class="track-detail">📞 Phone: ${order.customer_phone}</div>` : ""}
            ${order.delivery_city ? `<div class="track-detail">📍 Delivery city: ${order.delivery_city}</div>` : ""}
            ${order.delivery_address ? `<div class="track-detail">🏠 Delivery address: ${order.delivery_address}</div>` : ""}
            ${order.admin_note ? `<div class="track-review-note"><strong>Shop update</strong><span>${order.admin_note}</span></div>` : ""}
            ${order.customer_reply ? `<div class="track-customer-reply"><strong>Your reply</strong><span>${order.customer_reply}</span></div>` : ""}
            ${order.status === "Needs Customer Reply" ? `<div class="alternative-response"><strong>Approve the suggested alternative?</strong><textarea id="alternative-reply-${order.order_id}" rows="2" maxlength="1000" placeholder="Optional: e.g. Yes, please make it with red ribbon."></textarea><button type="button" class="btn-checkout-confirm" onclick="approveAlternative('${order.order_id}')">Approve alternative</button></div>` : ""}
            ${date ? `<div class="track-detail">📅 Placed: ${date}</div>` : ""}
            <div class="track-detail">🧾 Subtotal: Rs. ${order.subtotal.toLocaleString()}</div>
            <div class="track-detail">🚚 Delivery: Rs. ${(order.delivery_fee || 0).toLocaleString()}</div>
            ${order.discount ? `<div class="track-detail">🏷️ Discount: Rs. ${order.discount.toLocaleString()}</div>` : ""}
            <div class="track-detail">💰 Total: <strong>Rs. ${order.total.toLocaleString()}</strong></div>
            ${order.items ? `<div class="track-detail track-items">🛍️ ${order.items.map(item => `${item.product_name || item.product_id} × ${item.quantity}`).join(", ")}</div>` : ""}
        `;

    } catch (error) {
        resultEl.classList.add("nope");
        resultEl.innerHTML =
            `<div style="color:#ef4444;font-weight:700">❌ ${error.message}</div>
             <div style="font-size:.8rem;color:var(--muted);margin-top:4px">Please log in and use an order from your account.</div>`;
    }
}

async function openMyOrders() {
    if (!isLoggedIn()) {
        toast("Please log in to view your orders", "error");
        openLoginModal();
        return;
    }
    const list = document.getElementById("my-orders-list");
    list.innerHTML = `<div class="my-orders-loading">Loading your orders...</div>`;
    document.getElementById("track-result").classList.add("hidden");
    openModal("track-modal");
    try {
        const response = await fetch(`${API}/orders/mine`, { headers: authHeaderCustomer() });
        const orders = await response.json();
        if (!response.ok) throw new Error(orders.detail || "Could not load your orders");
        if (!orders.length) {
            list.innerHTML = `<div class="my-orders-empty">You have not placed an order yet.</div>`;
            return;
        }
        list.innerHTML = [...orders].reverse().map(order => {
            const date = order.created_at ? new Date(order.created_at).toLocaleDateString("en-PK", { day: "numeric", month: "short", year: "numeric" }) : "";
            return `<button type="button" class="my-order-card" onclick="viewMyOrder('${order.order_id}')"><span><strong>Order ${order.order_id}</strong><small>${date} · ${order.items.length} item${order.items.length === 1 ? "" : "s"}</small></span><span><b>Rs. ${order.total.toLocaleString()}</b><em class="my-order-status ${order.status}">${order.status}</em></span></button>`;
        }).join("");
    } catch (error) {
        list.innerHTML = `<div class="my-orders-empty">${error.message}</div>`;
    }
}

function viewMyOrder(orderId) {
    document.getElementById("track-order-id").value = orderId;
    trackOrder();
}

async function approveAlternative(orderId) {
    const reply = document.getElementById(`alternative-reply-${orderId}`).value.trim();
    try {
        const response = await fetch(`${API}/orders/${orderId}/customer-reply`, {
            method: "POST",
            headers: { "Content-Type": "application/json", ...authHeaderCustomer() },
            body: JSON.stringify({ reply })
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Could not save your response");
        toast("Alternative approved. Your order is now being prepared.", "success");
        trackOrder();
    } catch (error) {
        toast(error.message, "error");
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
        const pid = encodeURIComponent(String(p.product_id));
        const name = escapeHtml(p.name);
        const category = escapeHtml(p.category);
        const description = escapeHtml(p.description || "Handcrafted with love 🌸");

        return `
        <div class="product-card" style="animation-delay:${index * 0.05}s" onclick="openProductDetails(decodeURIComponent('${pid}'))">
            <div class="product-card-img">
            ${(p.image_urls?.[0] || p.image_url) ? `<img class="product-image" src="${API}${p.image_urls?.[0] || p.image_url}" alt="${name}" onerror="handleImageError(this, '&lt;span&gt;${icon}&lt;/span&gt;')" />` : `<span>${icon}</span>`}
                ${!inStock ? '<div style="position:absolute;top:12px;right:12px;background:#ef4444;color:white;padding:4px 12px;border-radius:10px;font-size:.7rem;font-weight:700">OUT OF STOCK</div>' : ''}
            </div>
            <div class="product-card-body">
                <div class="product-card-cat">${category}</div>
                <div class="product-card-name">${name}</div>
                <div class="product-card-desc">${description}</div>
                <div class="product-card-footer">
                    <div>
                        <div class="product-price">Rs. ${p.price.toLocaleString()}</div>
                        ${usdPrice ? `<span class="product-usd-price">≈ $${usdPrice} USD</span>` : ''}
                        <div class="product-stock-note">${inStock ? `${p.quantity} in stock` : "Out of stock"}</div>
                    </div>
                    ${inStock
                        ? `<button class="add-to-cart-btn" onclick="event.stopPropagation();openCustomization(decodeURIComponent('${pid}'))">Customize + Cart</button>`
                        : `<span class="out-of-stock-label">Unavailable</span>`
                    }
                </div>
            </div>
        </div>`;
    }).join("");
}

// ============================================================
// ABOUT STATS
// ============================================================
async function loadAboutStats() {
    try {
        const response = await fetch(`${API}/storefront/stats`);
        if (!response.ok) throw new Error("Could not load storefront stats");
        const stats = await response.json();
        document.getElementById("ab-customers").textContent = stats.customer_count + "+";
        document.getElementById("ab-orders").textContent = stats.order_count + "+";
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

    if (!isLoggedIn()) {
        message.textContent = "Please log in first to leave a review.";
        openLoginModal();
        return;
    }

    const rating = Number(document.getElementById("review-rating").value);
    const comment = document.getElementById("review-comment").value.trim();
    if (!Number.isInteger(rating) || rating < 1 || rating > 5) {
        message.textContent = "Please choose a rating from 1 to 5 stars.";
        return;
    }
    if (comment.length < 5) {
        message.textContent = "Please write at least 5 characters in your review.";
        return;
    }

    const button = event.target.querySelector("button[type='submit']");
    button.disabled = true;
    message.textContent = "Publishing...";
    try {
        const response = await fetch(`${API}/reviews/`, {
            method: "POST",
            headers: { "Content-Type": "application/json", ...authHeaderCustomer() },
            body: JSON.stringify({
                customer_id: document.getElementById("review-customer-id").value.trim(),
                rating,
                comment
            })
        });
        if (response.status === 401) {
            customerLogout();
            message.textContent = "Your session expired — please log in again.";
            return;
        }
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
updateAccountUI();

// If arriving from a "Log in" / "Register" link on another page (e.g. reviews.html),
// auto-open the matching modal.
const _entryParams = new URLSearchParams(window.location.search);
if (_entryParams.get("login") === "1") {
    openLoginModal();
} else if (_entryParams.get("register") === "1") {
    openRegisterModal();
}
updateCartCount();

// Show floating cart if there are items
if (cart.length > 0) {
    document.getElementById('floating-cart').classList.add('visible');
}

// ============================================================
// AI ASSISTANT WIDGET
// ============================================================
let agentHistory = [];       // {role: "user"|"model", text: string}
let agentBusy = false;
let agentPendingConfirm = false;

function agentUpdateGateUI() {
    const note = document.getElementById("agent-login-note");
    const form = document.getElementById("agent-form");
    if (!note || !form) return;
    if (isLoggedIn()) {
        note.classList.add("hidden");
        form.classList.remove("hidden");
    } else {
        note.classList.remove("hidden");
        form.classList.add("hidden");
        document.getElementById("agent-confirm-row")?.classList.add("hidden");
    }
}

function toggleAgentPanel() {
    const panel = document.getElementById("agent-panel");
    panel.classList.toggle("hidden");
    const isOpen = !panel.classList.contains("hidden");
    document.body.classList.toggle("agent-panel-open", isOpen);
    if (isOpen) {
        agentUpdateGateUI();
        if (isLoggedIn()) document.getElementById("agent-input").focus();
    }
}

function resetAgentChat() {
    agentHistory = [];
    agentPendingConfirm = false;
    document.getElementById("agent-confirm-row").classList.add("hidden");
    document.getElementById("agent-messages").innerHTML = `
        <div class="agent-msg agent-msg-model">
            Hi! Ask me about our products, place an order, check your past orders, or leave a review. 🌸
        </div>`;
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
    if (!isLoggedIn()) {
        agentUpdateGateUI();
        return;
    }
    agentBusy = true;
    document.getElementById("agent-send-btn").disabled = true;
    document.getElementById("agent-confirm-row").classList.add("hidden");
    agentPendingConfirm = false;

    agentAppendMessage("user", text);
    agentAppendTyping();

    try {
        const res = await fetch(`${API}/agent/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json", ...authHeaderCustomer() },
            body: JSON.stringify({ message: text, history: agentHistory })
        });

        agentRemoveTyping();

        if (res.status === 401) {
            agentAppendMessage("model", "Your session expired — please log in again.");
            customerLogout();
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
        }
    } catch (err) {
        agentRemoveTyping();
        agentAppendMessage("model", "⚠️ Couldn't reach the assistant. Please try again shortly.");
    } finally {
        agentBusy = false;
        document.getElementById("agent-send-btn").disabled = false;
    }
}

function submitAgentMessage(e) {
    e.preventDefault();
    if (!isLoggedIn()) {
        agentUpdateGateUI();
        openLoginModal();
        return false;
    }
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

agentUpdateGateUI();