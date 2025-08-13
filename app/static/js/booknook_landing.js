console.log("BookNook landing page loaded");

// Get CSRF token
function getCSRFToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]').value;
}

// Scroll functionality for hero section
const scrollBox = document.getElementById("herosection");
function scrollLeft() {
    scrollBox.scrollBy({ left: -300, behavior: "smooth" });
}
function scrollRight() {
    scrollBox.scrollBy({ left: 300, behavior: "smooth" });
}

// Scroll functionality for recent viewed section
const recentView = document.querySelector('.mainview.scroll-container');
if (recentView) {
    const scrollAmount = 300;
    const leftButton = document.createElement('button');
    leftButton.innerHTML = '<i class="fas fa-chevron-left"></i>';
    leftButton.className = 'scroll-btn left';
    const rightButton = document.createElement('button');
    rightButton.innerHTML = '<i class="fas fa-chevron-right"></i>';
    rightButton.className = 'scroll-btn right';
    
    recentView.parentElement.prepend(leftButton, rightButton);
    
    leftButton.addEventListener('click', () => {
        recentView.scrollBy({ left: -scrollAmount, behavior: 'smooth' });
    });
    rightButton.addEventListener('click', () => {
        recentView.scrollBy({ left: scrollAmount, behavior: 'smooth' });
    });
}

// Initialize recent views on page load
document.addEventListener('DOMContentLoaded', () => {
    fetchRecentViews();
});

let cart = [];

function showMessage(text, type) {
    const message = document.getElementById('message');
    message.textContent = text;
    message.className = `message ${type}`;
    message.style.display = 'block';
    setTimeout(() => {
        message.style.display = 'none';
        message.className = 'message';
    }, 3000);
}

function updateCartSummary() {
    const cartCount = cart.reduce((total, item) => total + item.quantity, 0);
    const cartTotal = cart.reduce((total, item) => total + item.quantity * item.price, 0).toFixed(2);
    document.getElementById('cart-count').textContent = cartCount;
    updateCartUI();
}

function updateCartUI() {
    const cartItems = document.getElementById('cart-items');
    cartItems.innerHTML = '';
    cart.forEach(item => {
        const itemElement = document.createElement('div');
        itemElement.className = 'cart-item';
        itemElement.innerHTML = `
            <span>${item.name} - $${item.price} x ${item.quantity}</span>
            <div>
                <button onclick="updateQuantity(${item.id}, ${item.quantity + 1})">+</button>
                <button onclick="updateQuantity(${item.id}, ${item.quantity - 1})">-</button>
                <button onclick="removeFromCart(${item.id})">Remove</button>
            </div>
        `;
        cartItems.appendChild(itemElement);
    });
}

async function addToCart(productId, productName, productPrice) {
    showMessage(`Adding ${productName} to cart...`, 'loading');
    try {
        const response = await fetch('/api/cart/add/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            },
            body: JSON.stringify({ product_id: productId, quantity: 1 }),
        });
        const data = await response.json();
        if (response.ok) {
            const existingItem = cart.find(item => item.id === productId);
            if (existingItem) {
                existingItem.quantity += 1;
            } else {
                cart.push({ id: productId, name: productName, price: productPrice, quantity: 1 });
            }
            updateCartSummary();
            showMessage(data.message, 'success');
        } else {
            showMessage(data.message || 'Failed to add to cart', 'error');
        }
    } catch (error) {
        showMessage('An error occurred. Please try again.', 'error');
        console.error('API call failed:', error);
    }
}

async function updateQuantity(productId, newQuantity) {
    if (newQuantity < 1) {
        removeFromCart(productId);
        return;
    }
    showMessage('Updating quantity...', 'loading');
    try {
        const response = await fetch('/api/cart/update/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            },
            body: JSON.stringify({ product_id: productId, quantity: newQuantity }),
        });
        const data = await response.json();
        if (response.ok) {
            const item = cart.find(item => item.id === productId);
            if (item) {
                item.quantity = newQuantity;
                updateCartSummary();
                showMessage(data.message, 'success');
            }
        } else {
            showMessage(data.message || 'Failed to update quantity', 'error');
        }
    } catch (error) {
        showMessage('An error occurred. Please try again.', 'error');
        console.error('API call failed:', error);
    }
}

async function removeFromCart(productId) {
    showMessage('Removing item...', 'loading');
    try {
        const response = await fetch('/api/cart/remove/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            },
            body: JSON.stringify({ product_id: productId }),
        });
        const data = await response.json();
        if (response.ok) {
            cart = cart.filter(item => item.id !== productId);
            updateCartSummary();
            showMessage(data.message, 'success');
        } else {
            showMessage(data.message || 'Failed to remove item', 'error');
        }
    } catch (error) {
        showMessage('An error occurred. Please try again.', 'error');
        console.error('API call failed:', error);
    }
}

async function trackRecentView(productId) {
    try {
        const response = await fetch(`/api/recent-view/${productId}/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            },
        });
        const data = await response.json();
        if (response.ok) {
            console.log('Recent view tracked:', data);
            fetchRecentViews();
        } else {
            console.error('Failed to track recent view:', data.message);
        }
    } catch (error) {
        console.error('Recent view API failed:', error);
    }
}

async function fetchRecentViews() {
    try {
        const response = await fetch('/api/recent-views/');
        const recentProducts = await response.json();
        const recentview = document.querySelector('.mainview');
        recentview.innerHTML = recentProducts.length ? '' : '<p>No recently viewed products.</p>';
        recentProducts.slice(0, 6).forEach(product => {
            recentview.innerHTML += `
                <a href="/single_product/${product.id}/">
                    <div class="views">
                        <img src="${product.image}" alt="${product.name}"
                             data-secondary-image="${product.secondary_image || product.image}"
                             onmouseover="this.src=this.dataset.secondaryImage"
                             onmouseout="this.src='${product.image}'" />
                    </div>
                </a>
            `;
        });
    } catch (error) {
        showMessage('Failed to load recent views.', 'error');
        console.error('Recent views API failed:', error);
    }
}

async function searchBooks() {
    const query = document.getElementById('search-input').value;
    const category = document.getElementById('categoire').value;
    try {
        const response = await fetch(`/api/search/?query=${encodeURIComponent(query)}&category=${encodeURIComponent(category)}`);
        const products = await response.json();
        updateProductSections(products);
    } catch (error) {
        showMessage('Search failed. Please try again.', 'error');
        console.error('Search API failed:', error);
    }
}

function updateProductSections(products) {
    const herosection = document.getElementById('herosection');
    const scrollContainers = document.querySelectorAll('.scroll-container');

    herosection.innerHTML = products.length ? '' : '<p>No products available.</p>';
    scrollContainers.forEach(container => container.innerHTML = products.length ? '' : '<p>No featured books available.</p>');

    products.slice(0, 6).forEach(product => {
        herosection.innerHTML += `
            <a href="/single_product/${product.id}/">
                <div class="img-card">
                    <img src="${product.image}" alt="${product.name}"
                         data-secondary-image="${product.secondary_image || product.image}"
                         onmouseover="this.src=this.dataset.secondaryImage"
                         onmouseout="this.src='${product.image}'" class="img2" />
                    <div class="info2">
                        <p>${product.description.split(' ').slice(0, 5).join(' ')}</p>
                    </div>
                </div>
            </a>
        `;
    });

    scrollContainers.forEach((container, index) => {
        products.slice(0, 8).forEach(product => {
            container.innerHTML += `
                <div class="card2">
                    <a href="/single_product/${product.id}/">
                        <img src="${product.image}" alt="${product.name}"
                             data-secondary-image="${product.secondary_image || product.image}"
                             onmouseover="this.src=this.dataset.secondaryImage"
                             onmouseout="this.src='${product.image}'" />
                        <div class="card-content">
                            <div class="card-title">${product.name}</div>
                            <div class="card-desc">${product.description.split(' ').slice(0, 5).join(' ')}</div>
                            <div class="price"><span>Price: <i class="fas fa-dollar"></i>${product.price}</span></div>
                            <div class="buy">
                                <button onclick="addToCart(${product.id}, '${product.name.replace(/'/g, "\\'")}', ${product.price})">Add to Cart</button>
                            </div>
                        </div>
                    </a>
                </div>
            `;
        });
    });
}

// Track recent views on product click
document.querySelectorAll('.mainview a, .herosection a, .scroll-container a').forEach(link => {
    link.addEventListener('click', (e) => {
        const href = e.currentTarget.getAttribute('href');
        const match = href.match(/\/single_product\/(\d+)\//);
        if (match) {
            const productId = match[1];
            trackRecentView(productId);
        }
    });
});