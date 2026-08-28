const API = "http://127.0.0.1:8000";
const savedCustomerId = localStorage.getItem("uzfa_customer_id") || "";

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

document.getElementById("review-customer-id").value = savedCustomerId;
document.getElementById("review-form").addEventListener("submit", async event => {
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
        localStorage.setItem("uzfa_customer_id", result.customer_id);
        event.target.reset();
        document.getElementById("review-customer-id").value = result.customer_id;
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
        localStorage.setItem("uzfa_customer_id", result.customer_id);
        document.getElementById("review-customer-id").value = result.customer_id;
        message.textContent = `Your ID is ${result.customer_id}.`;
        setTimeout(() => closeModal("lookup-modal"), 1000);
    } catch (error) { message.textContent = error.message; }
});

loadReviews();
