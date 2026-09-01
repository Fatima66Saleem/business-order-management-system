const API = "http://127.0.0.1:8000";

function openModal(id) {
    document.getElementById(id).classList.remove("hidden");
    document.body.style.overflow = "hidden";
}

function closeModal(id) {
    document.getElementById(id).classList.add("hidden");
    document.body.style.overflow = "";
}

function escapeHtml(value) {
    const element = document.createElement("div");
    element.textContent = value;
    return element.innerHTML;
}

// ============================================================
// ACCOUNT / LOGIN STATE
// (login itself happens on index.html — this page only reads the
// token/id/name that a previous login already saved to localStorage,
// since localStorage is shared across pages on the same origin.)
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

function customerLogout() {
    localStorage.removeItem("uzfa_token");
    localStorage.removeItem("uzfa_customer_id");
    localStorage.removeItem("uzfa_customer_name");
    updateAccountUI();
    updateReviewFormState();
}

function updateAccountUI() {
    const slot = document.getElementById("account-slot");
    if (!slot) return;
    if (isLoggedIn()) {
        const name = localStorage.getItem("uzfa_customer_name") || "Account";
        slot.innerHTML = `
            <span class="account-greeting">Hi, ${escapeHtml(name)}</span>
            <a href="#" class="account-logout" onclick="customerLogout(); return false;">Log out</a>
        `;
    } else {
        slot.innerHTML = `<a href="index.html?login=1#shop">Log in</a> <span class="account-sep">·</span> <a href="index.html?register=1#shop">Register</a>`;
    }
}

function updateReviewFormState() {
    const idField = document.getElementById("review-customer-id");
    const hint = document.getElementById("review-login-hint");
    const submitBtn = document.querySelector("#review-form button[type='submit']");
    if (isLoggedIn()) {
        idField.value = localStorage.getItem("uzfa_customer_id") || "";
        hint.innerHTML = "";
        submitBtn.disabled = false;
    } else {
        idField.value = "";
        idField.placeholder = "Log in to leave a review";
        hint.innerHTML = `<a href="index.html?login=1#shop">Log in to leave a review</a>`;
        submitBtn.disabled = true;
    }
}

async function loadReviews() {
    const list = document.getElementById("reviews-list");
    try {
        const response = await fetch(`${API}/reviews/`);
        const reviews = await response.json();
        if (!reviews.length) return;
        const average = reviews.reduce((sum, review) => sum + review.rating, 0) / reviews.length;
        document.getElementById("reviews-average").textContent = average.toFixed(1);
        document.getElementById("reviews-count").textContent = `${reviews.length} customer review${reviews.length === 1 ? "" : "s"}`;
        list.innerHTML = reviews.map(review => `
            <article class="review-card"><div class="stars">${"★".repeat(review.rating)}${"☆".repeat(5 - review.rating)}</div>
            <p>${escapeHtml(review.comment)}</p><strong>${escapeHtml(review.customer_name)}</strong><span>Verified customer</span></article>
        `).join("");
    } catch (error) {
        list.innerHTML = `<p class="reviews-empty">Reviews could not be loaded right now.</p>`;
    }
}

document.getElementById("review-form").addEventListener("submit", async event => {
    event.preventDefault();
    const message = document.getElementById("review-message");

    if (!isLoggedIn()) {
        message.textContent = "Please log in first to leave a review.";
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
        updateReviewFormState();
        message.textContent = "Thank you! Your review is now live.";
        loadReviews();
    } catch (error) {
        message.textContent = error.message;
    } finally {
        button.disabled = false;
    }
});

document.getElementById("lookup-form").addEventListener("submit", async event => {
    event.preventDefault();
    const message = document.getElementById("lookup-message");
    const params = new URLSearchParams();
    const phone = document.getElementById("lookup-phone").value.trim();
    const email = document.getElementById("lookup-email").value.trim();
    if (phone) params.set("phone", phone);
    if (email) params.set("email", email);
    if (!phone && !email) { message.textContent = "Please enter either your phone or email."; return; }
    try {
        const response = await fetch(`${API}/customers/lookup?${params}`);
        const result = await response.json();
        if (!response.ok) throw new Error(result.detail || "Customer not found");
        message.textContent = `Your ID is ${result.customer_id}. Log in with your password to leave a review.`;
        setTimeout(() => closeModal("lookup-modal"), 1600);
    } catch (error) { message.textContent = error.message; }
});

updateAccountUI();
updateReviewFormState();
loadReviews();
