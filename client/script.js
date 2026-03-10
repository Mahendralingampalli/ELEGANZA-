// =============================================
// ELEGANZA — Main Application JavaScript
// =============================================

const API = '/api';

// =============================================
// TOAST NOTIFICATION SYSTEM
// =============================================
function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container') || createToastContainer();
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    const icons = { success: '✓', error: '✗', info: 'ℹ', warning: '⚠' };
    toast.innerHTML = `<span class="toast-icon">${icons[type] || '✓'}</span><span>${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => toast.classList.add('show'), 10);
    setTimeout(() => { toast.classList.remove('show'); setTimeout(() => toast.remove(), 300); }, 3000);
}

function createToastContainer() {
    const c = document.createElement('div');
    c.id = 'toast-container';
    document.body.appendChild(c);
    return c;
}

// =============================================
// AUTH STATE
// =============================================
let currentUser = null;

async function checkAuth() {
    try {
        const res = await fetch(`${API}/auth/check`, { credentials: 'include' });
        const data = await res.json();
        currentUser = data.logged_in ? data.user : null;
        updateAuthUI();
    } catch (e) { currentUser = null; }
}

function updateAuthUI() {
    document.querySelectorAll('.auth-logged-in').forEach(el => el.style.display = currentUser ? '' : 'none');
    document.querySelectorAll('.auth-logged-out').forEach(el => el.style.display = currentUser ? 'none' : '');
    document.querySelectorAll('.auth-admin').forEach(el => el.style.display = currentUser?.role === 'admin' ? '' : 'none');
    document.querySelectorAll('.user-name-display').forEach(el => { if (currentUser) el.textContent = currentUser.full_name || currentUser.username; });
}

async function handleLogin(e) {
    e.preventDefault();
    const form = e.target;
    const res = await fetch(`${API}/auth/login`, {
        method: 'POST', credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: form.username.value, password: form.password.value })
    });
    const data = await res.json();
    if (res.ok) { currentUser = data.user; updateAuthUI(); showToast('Welcome back, ' + (currentUser.full_name || currentUser.username) + '!'); closeModal(); }
    else showToast(data.error, 'error');
}

async function handleRegister(e) {
    e.preventDefault();
    const form = e.target;
    if (form.password.value !== form.confirm_password.value) { showToast('Passwords do not match', 'error'); return; }
    const res = await fetch(`${API}/auth/register`, {
        method: 'POST', credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: form.username.value, email: form.email.value, password: form.password.value, full_name: form.full_name.value })
    });
    const data = await res.json();
    if (res.ok) { currentUser = data.user; updateAuthUI(); showToast('Account created! Welcome!'); closeModal(); }
    else showToast(data.error, 'error');
}

async function handleLogout() {
    await fetch(`${API}/auth/logout`, { method: 'POST', credentials: 'include' });
    currentUser = null; updateAuthUI();
    showToast('Logged out successfully');
    if (window.location.pathname.includes('admin') || window.location.pathname.includes('wishlist') || window.location.pathname.includes('orders')) {
        window.location.href = '/';
    }
}

// =============================================
// AUTH MODAL
// =============================================
function showLoginModal() {
    const modal = document.getElementById('auth-modal');
    if (modal) { modal.classList.add('active'); document.getElementById('login-form-section').style.display = ''; document.getElementById('register-form-section').style.display = 'none'; }
}

function showRegisterModal() {
    const modal = document.getElementById('auth-modal');
    if (modal) { modal.classList.add('active'); document.getElementById('login-form-section').style.display = 'none'; document.getElementById('register-form-section').style.display = ''; }
}

function closeModal() {
    document.querySelectorAll('.modal').forEach(m => m.classList.remove('active'));
}

// =============================================
// CART MANAGEMENT
// =============================================
function getCart() { return JSON.parse(localStorage.getItem('eleganza_cart') || '[]'); }
function saveCart(cart) { localStorage.setItem('eleganza_cart', JSON.stringify(cart)); updateCartCount(); }

function addToCart(id, name, price, image, size = 'M') {
    const cart = getCart();
    const existing = cart.find(i => i.id === id && i.size === size);
    if (existing) existing.quantity++;
    else cart.push({ id, name, price, image, size, quantity: 1 });
    saveCart(cart);
    showToast(`${name} added to cart!`);
}

function removeFromCart(id, size) {
    let cart = getCart();
    cart = cart.filter(i => !(i.id === id && i.size === size));
    saveCart(cart);
    if (typeof renderCart === 'function') renderCart();
}

function updateQuantity(id, size, qty) {
    const cart = getCart();
    const item = cart.find(i => i.id === id && i.size === size);
    if (item) { item.quantity = Math.max(1, qty); saveCart(cart); }
    if (typeof renderCart === 'function') renderCart();
}

function updateCartCount() {
    const cart = getCart();
    const count = cart.reduce((sum, i) => sum + i.quantity, 0);
    document.querySelectorAll('#cart-count, .cart-count-badge').forEach(el => el.textContent = count);
}

// =============================================
// WISHLIST
// =============================================
async function toggleWishlist(productId) {
    if (!currentUser) { showToast('Please login to add to wishlist', 'info'); showLoginModal(); return; }
    const res = await fetch(`${API}/wishlist`, {
        method: 'POST', credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ product_id: productId })
    });
    if (res.ok) showToast('Added to wishlist! ❤️');
}

async function removeWishlist(productId) {
    await fetch(`${API}/wishlist/${productId}`, { method: 'DELETE', credentials: 'include' });
    showToast('Removed from wishlist');
    if (typeof loadWishlist === 'function') loadWishlist();
}

// =============================================
// PRODUCT CARD GENERATOR
// =============================================
function createProductCard(product) {
    const stars = '★'.repeat(Math.round(product.avg_rating || 0)) + '☆'.repeat(5 - Math.round(product.avg_rating || 0));
    const stockBadge = product.stock <= 5 ? `<span class="stock-badge">Only ${product.stock} left!</span>` : '';

    return `
    <div class="product-card" onclick="window.location.href='product.html?id=${product.id}'">
        <div class="product-image-wrap">
            <img src="${product.image_url}" alt="${product.name}" class="product-image" loading="lazy"
                 onerror="this.src='https://via.placeholder.com/500x700?text=Image+Unavailable'">
            ${stockBadge}
            <button class="wishlist-btn" onclick="event.stopPropagation(); toggleWishlist(${product.id})" title="Add to Wishlist">♡</button>
            <div class="image-zoom-overlay">🔍 Quick View</div>
        </div>
        <div class="product-info">
            <div class="product-rating"><span class="stars">${stars}</span> <span class="review-count">(${product.review_count || 0})</span></div>
            <h3 class="product-title">${product.name}</h3>
            <p class="product-price">₹${product.price.toFixed(2)}</p>
            <button class="add-to-cart" onclick="event.stopPropagation(); addToCart(${product.id}, '${product.name.replace(/'/g, "\\'")}', ${product.price}, '${product.image_url}')">Add to Cart</button>
        </div>
    </div>`;
}

// =============================================
// SKELETON LOADER
// =============================================
function showSkeletons(container, count = 8) {
    container.innerHTML = Array(count).fill(`
        <div class="skeleton-card">
            <div class="skeleton skeleton-image"></div>
            <div class="skeleton-info">
                <div class="skeleton skeleton-text-sm"></div>
                <div class="skeleton skeleton-text"></div>
                <div class="skeleton skeleton-text-sm"></div>
                <div class="skeleton skeleton-btn"></div>
            </div>
        </div>
    `).join('');
}

// =============================================
// CHATBOT
// =============================================
function initChatbot() {
    const chatHTML = `
    <div class="chatbot-toggle" id="chatbotToggle" onclick="toggleChatbot()">
        <span class="chat-icon">💬</span>
        <span class="chat-pulse"></span>
    </div>
    <div class="chatbot-window" id="chatbotWindow">
        <div class="chatbot-header">
            <div class="chatbot-avatar">E</div>
            <div><strong>Ella</strong><br><small>Style Assistant</small></div>
            <button onclick="toggleChatbot()" class="chatbot-close">✕</button>
        </div>
        <div class="chatbot-messages" id="chatMessages">
            <div class="chat-msg bot"><div class="chat-bubble">Hi! I'm Ella, your Eleganza style assistant! 🌟 How can I help you today?</div></div>
        </div>
        <form class="chatbot-input" onsubmit="sendChat(event)">
            <input type="text" id="chatInput" placeholder="Ask about styles, sizes, shipping..." autocomplete="off">
            <button type="submit">➤</button>
        </form>
    </div>`;
    document.body.insertAdjacentHTML('beforeend', chatHTML);
}

function toggleChatbot() {
    document.getElementById('chatbotWindow').classList.toggle('open');
}

async function sendChat(e) {
    e.preventDefault();
    const input = document.getElementById('chatInput');
    const msg = input.value.trim();
    if (!msg) return;

    const messages = document.getElementById('chatMessages');
    messages.innerHTML += `<div class="chat-msg user"><div class="chat-bubble">${msg}</div></div>`;
    input.value = '';
    messages.scrollTop = messages.scrollHeight;

    // Typing indicator
    messages.innerHTML += `<div class="chat-msg bot typing" id="typingIndicator"><div class="chat-bubble">●●●</div></div>`;
    messages.scrollTop = messages.scrollHeight;

    try {
        const res = await fetch(`${API}/chatbot`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: msg })
        });
        const data = await res.json();
        document.getElementById('typingIndicator')?.remove();
        messages.innerHTML += `<div class="chat-msg bot"><div class="chat-bubble">${data.response.replace(/\n/g, '<br>')}</div></div>`;
    } catch (err) {
        document.getElementById('typingIndicator')?.remove();
        messages.innerHTML += `<div class="chat-msg bot"><div class="chat-bubble">Sorry, I'm having trouble connecting. Please try again!</div></div>`;
    }
    messages.scrollTop = messages.scrollHeight;
}

// =============================================
// DARK MODE
// =============================================
function initDarkMode() {
    const saved = localStorage.getItem('eleganza_dark_mode');
    if (saved === 'true') document.body.classList.add('dark-mode');

    const btn = document.createElement('button');
    btn.className = 'dark-mode-toggle';
    btn.innerHTML = document.body.classList.contains('dark-mode') ? '☀️' : '🌙';
    btn.onclick = () => {
        document.body.classList.toggle('dark-mode');
        const isDark = document.body.classList.contains('dark-mode');
        localStorage.setItem('eleganza_dark_mode', isDark);
        btn.innerHTML = isDark ? '☀️' : '🌙';
    };
    document.body.appendChild(btn);
}

// =============================================
// PAGE TRANSITIONS
// =============================================
function initPageTransitions() {
    document.querySelectorAll('a[href]').forEach(link => {
        const href = link.getAttribute('href');
        if (href && !href.startsWith('#') && !href.startsWith('http') && !href.startsWith('javascript')) {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                document.body.classList.add('page-exit');
                setTimeout(() => window.location.href = href, 300);
            });
        }
    });
    document.body.classList.add('page-enter');
}

// =============================================
// INITIALIZE
// =============================================
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    updateCartCount();
    initDarkMode();
    initChatbot();
    setTimeout(initPageTransitions, 100);

    // Load products for homepage
    const container = document.getElementById('products-container');
    if (container && (window.location.pathname === '/' || window.location.pathname.endsWith('index.html'))) {
        showSkeletons(container, 8);
        fetch(`${API}/products?featured=1&per_page=8`)
            .then(r => r.json())
            .then(data => {
                const products = data.products || data;
                if (products.length === 0) { container.innerHTML = '<p style="text-align:center;grid-column:1/-1">No products found.</p>'; return; }
                container.innerHTML = products.map(createProductCard).join('');
            })
            .catch(() => { container.innerHTML = '<p style="text-align:center;grid-column:1/-1;color:red">Failed to load products.</p>'; });
    }
});
