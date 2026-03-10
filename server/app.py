import os
import sqlite3
import hashlib
import math
import logging
import webbrowser
from datetime import datetime
from functools import wraps
from typing import Any

from flask import Flask, jsonify, request, send_from_directory, session, render_template_string  # pyre-ignore[21]
from flask_cors import CORS  # pyre-ignore[21]
from werkzeug.security import generate_password_hash, check_password_hash  # pyre-ignore[21]
from dotenv import load_dotenv  # pyre-ignore[21]

# =============================================
# APP CONFIGURATION
# =============================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, '.env'))

DATABASE = os.path.join(BASE_DIR, 'store.db')
CLIENT_DIR = os.path.join(os.path.dirname(BASE_DIR), 'client')

app = Flask(__name__, static_folder=CLIENT_DIR, static_url_path='')
app.secret_key = os.environ.get('SECRET_KEY', 'eleganza-fallback-secret-key-2026')
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
CORS(app, supports_credentials=True)

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')


# =============================================
# DATABASE HELPERS
# =============================================
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = sqlite3.connect(DATABASE)
    with open(os.path.join(BASE_DIR, 'schema.sql'), 'r') as f:
        conn.executescript(f.read())
    conn.close()
    print("Database initialized successfully.")


def hash_password(password):
    """Hash password using werkzeug's secure method (pbkdf2:sha256)."""
    return generate_password_hash(password, method='pbkdf2:sha256')


def verify_password(stored_hash, password):
    """Verify password. Supports both new werkzeug hashes and legacy SHA-256."""
    # Check if this is a legacy SHA-256 hash (64 char hex string)
    if len(stored_hash) == 64 and all(c in '0123456789abcdef' for c in stored_hash):
        return stored_hash == hashlib.sha256(password.encode()).hexdigest()
    # Otherwise use werkzeug's check
    return check_password_hash(stored_hash, password)


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Login required'}), 401
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Login required'}), 401
        if session.get('role') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated


# =============================================
# STATIC FILE SERVING
# =============================================
@app.route('/')
def serve_index():
    return send_from_directory(CLIENT_DIR, 'index.html')


@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory(CLIENT_DIR, filename)


# =============================================
# AUTH ENDPOINTS
# =============================================
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '').strip()
    full_name = data.get('full_name', '').strip()

    if not username or not email or not password:
        return jsonify({'error': 'Username, email, and password are required'}), 400

    if len(password) < 4:
        return jsonify({'error': 'Password must be at least 4 characters'}), 400

    db = get_db()
    try:
        db.execute(
            "INSERT INTO users (username, email, password_hash, full_name) VALUES (?, ?, ?, ?)",
            (username, email, hash_password(password), full_name)
        )
        db.commit()
        user = db.execute("SELECT id, username, email, full_name, role FROM users WHERE username = ?", (username,)).fetchone()
        session['user_id'] = user['id']
        session['role'] = user['role']
        return jsonify({'message': 'Registration successful', 'user': dict(user)}), 201
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Username or email already exists'}), 409
    finally:
        db.close()


@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    db = get_db()
    user = db.execute(
        "SELECT id, username, email, full_name, role, password_hash FROM users WHERE username = ? OR email = ?",
        (username, username)
    ).fetchone()
    db.close()

    if not user or not verify_password(user['password_hash'], password):
        return jsonify({'error': 'Invalid credentials'}), 401

    # Auto-upgrade legacy SHA-256 hashes to werkzeug hashes on login
    if len(user['password_hash']) == 64:
        db2 = get_db()
        db2.execute("UPDATE users SET password_hash = ? WHERE id = ?",
                    (hash_password(password), user['id']))
        db2.commit()
        db2.close()
        app.logger.info(f"Upgraded password hash for user: {user['username']}")

    session['user_id'] = user['id']
    session['role'] = user['role']
    return jsonify({
        'message': 'Login successful',
        'user': {'id': user['id'], 'username': user['username'], 'email': user['email'],
                 'full_name': user['full_name'], 'role': user['role']}
    })


@app.route('/api/auth/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out successfully'})


@app.route('/api/auth/profile', methods=['GET'])
@login_required
def get_profile():
    db = get_db()
    user = db.execute("SELECT id, username, email, full_name, phone, address, role, created_at FROM users WHERE id = ?",
                      (session['user_id'],)).fetchone()
    db.close()
    return jsonify(dict(user))


@app.route('/api/auth/profile', methods=['PUT'])
@login_required
def update_profile():
    data = request.json
    db = get_db()
    db.execute("UPDATE users SET full_name=?, phone=?, address=? WHERE id=?",
               (data.get('full_name', ''), data.get('phone', ''), data.get('address', ''), session['user_id']))
    db.commit()
    db.close()
    return jsonify({'message': 'Profile updated'})


@app.route('/api/auth/check', methods=['GET'])
def check_auth():
    if 'user_id' in session:
        db = get_db()
        user = db.execute("SELECT id, username, email, full_name, role FROM users WHERE id = ?",
                          (session['user_id'],)).fetchone()
        db.close()
        if user:
            return jsonify({'logged_in': True, 'user': dict(user)})
    return jsonify({'logged_in': False})


# =============================================
# PRODUCTS ENDPOINTS (with search, filter, sort, pagination)
# =============================================
@app.route('/api/products')
def get_products():
    db = get_db()
    query = "SELECT p.*, c.name as category_name, c.slug as category_slug FROM products p JOIN categories c ON p.category_id = c.id WHERE 1=1"
    params: list[Any] = []

    # Search
    search = request.args.get('search', '').strip()
    if search:
        query += " AND (p.name LIKE ? OR p.description LIKE ?)"
        params.extend([f'%{search}%', f'%{search}%'])

    # Category filter
    category = request.args.get('category', '').strip()
    if category:
        query += " AND c.slug = ?"
        params.append(category)

    # Price filter
    min_price = request.args.get('min_price')
    max_price = request.args.get('max_price')
    if min_price:
        query += " AND p.price >= ?"
        params.append(float(min_price))
    if max_price:
        query += " AND p.price <= ?"
        params.append(float(max_price))

    # Featured only
    featured = request.args.get('featured')
    if featured == '1':
        query += " AND p.featured = 1"

    # Sorting
    sort = request.args.get('sort', 'newest')
    if sort == 'price-low':
        query += " ORDER BY p.price ASC"
    elif sort == 'price-high':
        query += " ORDER BY p.price DESC"
    elif sort == 'name':
        query += " ORDER BY p.name ASC"
    elif sort == 'popular':
        query += " ORDER BY p.stock ASC"
    else:
        query += " ORDER BY p.created_at DESC"

    # Pagination
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 8))
    offset = (page - 1) * per_page

    # Get total count
    count_query = query.replace("SELECT p.*, c.name as category_name, c.slug as category_slug", "SELECT COUNT(*)")
    total = db.execute(count_query, params).fetchone()[0]

    query += " LIMIT ? OFFSET ?"
    params.extend([per_page, offset])

    products = db.execute(query, params).fetchall()

    # Get average ratings
    result = []
    for p in products:
        pd = dict(p)
        avg = db.execute("SELECT AVG(rating) as avg_rating, COUNT(*) as review_count FROM reviews WHERE product_id = ?",
                         (p['id'],)).fetchone()
        avg_val: float = float(avg['avg_rating']) if avg['avg_rating'] else 0.0
        pd['avg_rating'] = round(avg_val, 1) if avg['avg_rating'] else 0  # pyre-ignore[6]
        pd['review_count'] = avg['review_count']
        result.append(pd)

    db.close()
    return jsonify({
        'products': result,
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': math.ceil(total / per_page)
    })


@app.route('/api/products/<int:product_id>')
def get_product(product_id):
    db = get_db()
    product = db.execute(
        "SELECT p.*, c.name as category_name, c.slug as category_slug FROM products p JOIN categories c ON p.category_id = c.id WHERE p.id = ?",
        (product_id,)
    ).fetchone()

    if not product:
        db.close()
        return jsonify({'error': 'Product not found'}), 404

    pd: dict[str, Any] = dict(product)

    # Rating info
    avg = db.execute("SELECT AVG(rating) as avg_rating, COUNT(*) as review_count FROM reviews WHERE product_id = ?",
                     (product_id,)).fetchone()
    avg_val: float = float(avg['avg_rating']) if avg['avg_rating'] else 0.0
    pd['avg_rating'] = round(avg_val, 1) if avg['avg_rating'] else 0  # pyre-ignore[6]
    pd['review_count'] = avg['review_count']

    # Reviews
    reviews = db.execute(
        "SELECT r.*, u.username, u.full_name FROM reviews r JOIN users u ON r.user_id = u.id WHERE r.product_id = ? ORDER BY r.created_at DESC",
        (product_id,)
    ).fetchall()
    pd['reviews'] = [dict(r) for r in reviews]

    # Related products (same category, exclude current)
    related = db.execute(
        "SELECT id, name, slug, price, image_url FROM products WHERE category_id = ? AND id != ? ORDER BY RANDOM() LIMIT 4",
        (product['category_id'], product_id)
    ).fetchall()
    pd['related'] = [dict(r) for r in related]

    # Check wishlist
    if 'user_id' in session:
        wl = db.execute("SELECT id FROM wishlist WHERE user_id = ? AND product_id = ?",
                        (session['user_id'], product_id)).fetchone()
        pd['in_wishlist'] = wl is not None
    else:
        pd['in_wishlist'] = False

    db.close()
    return jsonify(pd)


# =============================================
# CATEGORIES
# =============================================
@app.route('/api/categories')
def get_categories():
    db = get_db()
    categories = db.execute("SELECT * FROM categories").fetchall()
    db.close()
    return jsonify([dict(c) for c in categories])


# =============================================
# REVIEWS
# =============================================
@app.route('/api/reviews', methods=['POST'])
@login_required
def add_review():
    data = request.json
    product_id = data.get('product_id')
    rating = data.get('rating')
    comment = data.get('comment', '').strip()

    if not product_id or not rating:
        return jsonify({'error': 'Product ID and rating required'}), 400

    if int(rating) < 1 or int(rating) > 5:
        return jsonify({'error': 'Rating must be 1-5'}), 400

    db = get_db()
    db.execute("INSERT INTO reviews (product_id, user_id, rating, comment) VALUES (?, ?, ?, ?)",
               (product_id, session['user_id'], int(rating), comment))
    db.commit()
    db.close()
    return jsonify({'message': 'Review added successfully'}), 201


# =============================================
# WISHLIST
# =============================================
@app.route('/api/wishlist', methods=['GET'])
@login_required
def get_wishlist():
    db = get_db()
    items = db.execute(
        """SELECT p.id, p.name, p.slug, p.price, p.image_url, p.stock, w.created_at as added_at
           FROM wishlist w JOIN products p ON w.product_id = p.id WHERE w.user_id = ? ORDER BY w.created_at DESC""",
        (session['user_id'],)
    ).fetchall()
    db.close()
    return jsonify([dict(i) for i in items])


@app.route('/api/wishlist', methods=['POST'])
@login_required
def add_to_wishlist():
    data = request.json
    product_id = data.get('product_id')
    db = get_db()
    try:
        db.execute("INSERT INTO wishlist (user_id, product_id) VALUES (?, ?)",
                   (session['user_id'], product_id))
        db.commit()
        return jsonify({'message': 'Added to wishlist'}), 201
    except sqlite3.IntegrityError:
        return jsonify({'message': 'Already in wishlist'}), 200
    finally:
        db.close()


@app.route('/api/wishlist/<int:product_id>', methods=['DELETE'])
@login_required
def remove_from_wishlist(product_id):
    db = get_db()
    db.execute("DELETE FROM wishlist WHERE user_id = ? AND product_id = ?",
               (session['user_id'], product_id))
    db.commit()
    db.close()
    return jsonify({'message': 'Removed from wishlist'})


# =============================================
# CHECKOUT & ORDERS
# =============================================
@app.route('/api/checkout', methods=['POST'])
def checkout():
    data = request.json
    items = data.get('items', [])
    shipping = data.get('shipping', {})
    coupon_code = data.get('coupon_code', '').strip()

    if not items:
        return jsonify({'error': 'Cart is empty'}), 400

    db = get_db()
    calculated_total = 0
    order_items = []

    for item in items:
        try:
            pid = int(item.get('id', 0))
            qty = max(1, int(item.get('quantity', 1)))
            size = item.get('size', 'M')
        except (ValueError, TypeError):
            db.close()
            return jsonify({'error': 'Invalid item data'}), 400

        product = db.execute("SELECT id, name, price, stock FROM products WHERE id = ?", (pid,)).fetchone()
        if not product:
            db.close()
            return jsonify({'error': f'Product ID {pid} not found'}), 404
        if product['stock'] < qty:
            db.close()
            return jsonify({'error': f'{product["name"]} only has {product["stock"]} left'}), 400

        line_total = product['price'] * qty
        calculated_total += line_total
        order_items.append((pid, qty, size, product['price']))

    # Apply coupon
    discount = 0
    if coupon_code:
        coupon = db.execute(
            "SELECT * FROM coupons WHERE code = ? AND active = 1 AND (expires_at IS NULL OR expires_at >= date('now'))",
            (coupon_code,)
        ).fetchone()
        if coupon and calculated_total >= coupon['min_order'] and coupon['used_count'] < coupon['max_uses']:
            discount = calculated_total * (coupon['discount_percent'] / 100)
            db.execute("UPDATE coupons SET used_count = used_count + 1 WHERE id = ?", (coupon['id'],))

    final_total = calculated_total - discount
    user_id = session.get('user_id')

    cursor = db.execute(
        """INSERT INTO orders (user_id, total_amount, discount_amount, coupon_code, status,
           shipping_name, shipping_email, shipping_phone, shipping_address)
           VALUES (?, ?, ?, ?, 'confirmed', ?, ?, ?, ?)""",
        (user_id, final_total, discount, coupon_code,
         shipping.get('name', ''), shipping.get('email', ''),
         shipping.get('phone', ''), shipping.get('address', ''))
    )
    order_id = cursor.lastrowid

    for pid, qty, size, price in order_items:
        db.execute("INSERT INTO order_items (order_id, product_id, quantity, size, price) VALUES (?, ?, ?, ?, ?)",
                   (order_id, pid, qty, size, price))
        db.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (qty, pid))

    db.commit()
    db.close()
    return jsonify({
        'message': 'Order placed successfully!',
        'order_id': order_id,
        'total': final_total,
        'discount': discount
    }), 201


@app.route('/api/orders', methods=['GET'])
@login_required
def get_orders():
    db = get_db()
    orders = db.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC",
        (session['user_id'],)
    ).fetchall()

    result = []
    for order in orders:
        od = dict(order)
        items = db.execute(
            """SELECT oi.*, p.name, p.image_url FROM order_items oi
               JOIN products p ON oi.product_id = p.id WHERE oi.order_id = ?""",
            (order['id'],)
        ).fetchall()
        od['items'] = [dict(i) for i in items]
        result.append(od)

    db.close()
    return jsonify(result)


# =============================================
# COUPONS
# =============================================
@app.route('/api/coupons/validate', methods=['POST'])
def validate_coupon():
    data = request.json
    code = data.get('code', '').strip().upper()
    cart_total = float(data.get('cart_total', 0))

    db = get_db()
    coupon = db.execute(
        "SELECT * FROM coupons WHERE code = ? AND active = 1 AND (expires_at IS NULL OR expires_at >= date('now'))",
        (code,)
    ).fetchone()
    db.close()

    if not coupon:
        return jsonify({'valid': False, 'error': 'Invalid or expired coupon'}), 400
    if cart_total < coupon['min_order']:
        return jsonify({'valid': False, 'error': f'Minimum order ₹{coupon["min_order"]} required'}), 400
    if coupon['used_count'] >= coupon['max_uses']:
        return jsonify({'valid': False, 'error': 'Coupon usage limit reached'}), 400

    discount_val: float = float(cart_total * (coupon['discount_percent'] / 100))
    final_discount: float = round(discount_val, 2)  # pyre-ignore[6]
    final_total: float = round(float(cart_total) - discount_val, 2)  # pyre-ignore[6]
    return jsonify({
        'valid': True,
        'discount_percent': coupon['discount_percent'],
        'discount_amount': final_discount,
        'new_total': final_total
    })


# =============================================
# CONTACT
# =============================================
@app.route('/api/contact', methods=['POST'])
def contact():
    data = request.json
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    subject = data.get('subject', '').strip()
    message = data.get('message', '').strip()

    if not all([name, email, subject, message]):
        return jsonify({'error': 'All fields are required'}), 400

    db = get_db()
    db.execute("INSERT INTO contact_messages (name, email, subject, message) VALUES (?, ?, ?, ?)",
               (name, email, subject, message))
    db.commit()
    db.close()
    return jsonify({'message': 'Message sent successfully! We will get back to you soon.'}), 201


# =============================================
# ADMIN ENDPOINTS
# =============================================
@app.route('/api/admin/dashboard', methods=['GET'])
@admin_required
def admin_dashboard():
    db = get_db()
    stats = {
        'total_products': db.execute("SELECT COUNT(*) FROM products").fetchone()[0],
        'total_orders': db.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
        'total_users': db.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        'total_revenue': db.execute("SELECT COALESCE(SUM(total_amount), 0) FROM orders").fetchone()[0],
        'total_reviews': db.execute("SELECT COUNT(*) FROM reviews").fetchone()[0],
        'total_messages': db.execute("SELECT COUNT(*) FROM contact_messages WHERE read_status = 0").fetchone()[0],
        'low_stock': db.execute("SELECT COUNT(*) FROM products WHERE stock < 10").fetchone()[0],
    }
    recent_orders = db.execute("SELECT o.*, u.username FROM orders o LEFT JOIN users u ON o.user_id = u.id ORDER BY o.created_at DESC LIMIT 10").fetchall()
    stats['recent_orders'] = [dict(o) for o in recent_orders]

    recent_messages = db.execute("SELECT * FROM contact_messages ORDER BY created_at DESC LIMIT 10").fetchall()
    stats['recent_messages'] = [dict(m) for m in recent_messages]

    db.close()
    return jsonify(stats)


@app.route('/api/admin/products', methods=['POST'])
@admin_required
def admin_add_product():
    data = request.json
    db = get_db()
    db.execute(
        "INSERT INTO products (category_id, name, slug, description, price, image_url, stock, sizes, featured) VALUES (?,?,?,?,?,?,?,?,?)",
        (data['category_id'], data['name'], data['slug'], data.get('description', ''),
         data['price'], data.get('image_url', ''), data.get('stock', 0),
         data.get('sizes', 'S,M,L,XL'), data.get('featured', 0))
    )
    db.commit()
    db.close()
    return jsonify({'message': 'Product added'}), 201


@app.route('/api/admin/products/<int:pid>', methods=['PUT'])
@admin_required
def admin_update_product(pid):
    data = request.json
    db = get_db()
    db.execute(
        "UPDATE products SET name=?, description=?, price=?, stock=?, image_url=?, sizes=?, featured=? WHERE id=?",
        (data['name'], data.get('description', ''), data['price'], data.get('stock', 0),
         data.get('image_url', ''), data.get('sizes', ''), data.get('featured', 0), pid)
    )
    db.commit()
    db.close()
    return jsonify({'message': 'Product updated'})


@app.route('/api/admin/products/<int:pid>', methods=['DELETE'])
@admin_required
def admin_delete_product(pid):
    db = get_db()
    db.execute("DELETE FROM products WHERE id = ?", (pid,))
    db.commit()
    db.close()
    return jsonify({'message': 'Product deleted'})


@app.route('/api/admin/orders/<int:oid>', methods=['PUT'])
@admin_required
def admin_update_order(oid):
    data = request.json
    db = get_db()
    db.execute("UPDATE orders SET status = ? WHERE id = ?", (data['status'], oid))
    db.commit()
    db.close()
    return jsonify({'message': 'Order status updated'})


@app.route('/api/admin/messages/<int:mid>/read', methods=['PUT'])
@admin_required
def admin_mark_read(mid):
    db = get_db()
    db.execute("UPDATE contact_messages SET read_status = 1 WHERE id = ?", (mid,))
    db.commit()
    db.close()
    return jsonify({'message': 'Marked as read'})


@app.route('/api/admin/products', methods=['GET'])
@admin_required
def admin_list_products():
    db = get_db()
    products = db.execute(
        "SELECT p.*, c.name as category_name FROM products p JOIN categories c ON p.category_id = c.id ORDER BY p.id DESC"
    ).fetchall()
    db.close()
    return jsonify([dict(p) for p in products])


@app.route('/api/admin/users', methods=['GET'])
@admin_required
def admin_list_users():
    db = get_db()
    users = db.execute("SELECT id, username, email, full_name, phone, role, created_at FROM users ORDER BY id DESC").fetchall()
    db.close()
    return jsonify([dict(u) for u in users])


@app.route('/api/admin/users/<int:uid>', methods=['DELETE'])
@admin_required
def admin_delete_user(uid):
    if uid == session.get('user_id'):
        return jsonify({'error': 'Cannot delete yourself'}), 400
    db = get_db()
    db.execute("DELETE FROM reviews WHERE user_id = ?", (uid,))
    db.execute("DELETE FROM wishlist WHERE user_id = ?", (uid,))
    db.execute("DELETE FROM users WHERE id = ?", (uid,))
    db.commit()
    db.close()
    return jsonify({'message': 'User deleted'})


@app.route('/api/admin/orders', methods=['GET'])
@admin_required
def admin_list_orders():
    db = get_db()
    orders = db.execute(
        "SELECT o.*, u.username FROM orders o LEFT JOIN users u ON o.user_id = u.id ORDER BY o.created_at DESC"
    ).fetchall()
    result = []
    for order in orders:
        od = dict(order)
        items = db.execute(
            "SELECT oi.*, p.name, p.image_url FROM order_items oi JOIN products p ON oi.product_id = p.id WHERE oi.order_id = ?",
            (order['id'],)
        ).fetchall()
        od['items'] = [dict(i) for i in items]
        result.append(od)
    db.close()
    return jsonify(result)


@app.route('/api/admin/coupons', methods=['GET'])
@admin_required
def admin_list_coupons():
    db = get_db()
    coupons = db.execute("SELECT * FROM coupons ORDER BY id DESC").fetchall()
    db.close()
    return jsonify([dict(c) for c in coupons])


@app.route('/api/admin/coupons', methods=['POST'])
@admin_required
def admin_add_coupon():
    data = request.json
    db = get_db()
    try:
        db.execute(
            "INSERT INTO coupons (code, discount_percent, min_order, max_uses, active, expires_at) VALUES (?,?,?,?,?,?)",
            (data['code'].upper(), data['discount_percent'], data.get('min_order', 0),
             data.get('max_uses', 100), data.get('active', 1), data.get('expires_at', ''))
        )
        db.commit()
        return jsonify({'message': 'Coupon created'}), 201
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Coupon code already exists'}), 409
    finally:
        db.close()


@app.route('/api/admin/coupons/<int:cid>', methods=['PUT'])
@admin_required
def admin_update_coupon(cid):
    data = request.json
    db = get_db()
    db.execute("UPDATE coupons SET active = ? WHERE id = ?", (data.get('active', 1), cid))
    db.commit()
    db.close()
    return jsonify({'message': 'Coupon updated'})


@app.route('/api/admin/coupons/<int:cid>', methods=['DELETE'])
@admin_required
def admin_delete_coupon(cid):
    db = get_db()
    db.execute("DELETE FROM coupons WHERE id = ?", (cid,))
    db.commit()
    db.close()
    return jsonify({'message': 'Coupon deleted'})


@app.route('/api/admin/reviews', methods=['GET'])
@admin_required
def admin_list_reviews():
    db = get_db()
    reviews = db.execute(
        "SELECT r.*, u.username, p.name as product_name FROM reviews r JOIN users u ON r.user_id = u.id JOIN products p ON r.product_id = p.id ORDER BY r.created_at DESC"
    ).fetchall()
    db.close()
    return jsonify([dict(r) for r in reviews])


@app.route('/api/admin/reviews/<int:rid>', methods=['DELETE'])
@admin_required
def admin_delete_review(rid):
    db = get_db()
    db.execute("DELETE FROM reviews WHERE id = ?", (rid,))
    db.commit()
    db.close()
    return jsonify({'message': 'Review deleted'})


# =============================================
# ADMIN — FULL MESSAGE MANAGEMENT
# =============================================
@app.route('/api/admin/messages', methods=['GET'])
@admin_required
def admin_list_messages():
    db = get_db()
    messages = db.execute("SELECT * FROM contact_messages ORDER BY created_at DESC").fetchall()
    db.close()
    return jsonify([dict(m) for m in messages])


@app.route('/api/admin/messages/<int:mid>', methods=['DELETE'])
@admin_required
def admin_delete_message(mid):
    db = get_db()
    db.execute("DELETE FROM contact_messages WHERE id = ?", (mid,))
    db.commit()
    db.close()
    return jsonify({'message': 'Message deleted'})


# =============================================
# ADMIN — USER ROLE MANAGEMENT
# =============================================
@app.route('/api/admin/users/<int:uid>/role', methods=['PUT'])
@admin_required
def admin_update_user_role(uid):
    data = request.json
    new_role = data.get('role', 'customer')
    if new_role not in ('customer', 'admin'):
        return jsonify({'error': 'Invalid role'}), 400
    if uid == session.get('user_id'):
        return jsonify({'error': 'Cannot change your own role'}), 400
    db = get_db()
    db.execute("UPDATE users SET role = ? WHERE id = ?", (new_role, uid))
    db.commit()
    db.close()
    return jsonify({'message': f'User role updated to {new_role}'})


# =============================================
# ADMIN — ANALYTICS
# =============================================
@app.route('/api/admin/analytics', methods=['GET'])
@admin_required
def admin_analytics():
    db = get_db()

    # Monthly revenue for the last 12 months
    monthly_revenue = db.execute("""
        SELECT strftime('%Y-%m', created_at) as month,
               SUM(total_amount) as revenue,
               COUNT(*) as order_count
        FROM orders
        GROUP BY strftime('%Y-%m', created_at)
        ORDER BY month DESC
        LIMIT 12
    """).fetchall()

    # Top 10 selling products
    top_products = db.execute("""
        SELECT p.name, p.image_url, SUM(oi.quantity) as total_sold,
               SUM(oi.quantity * oi.price) as total_revenue
        FROM order_items oi JOIN products p ON oi.product_id = p.id
        GROUP BY oi.product_id
        ORDER BY total_sold DESC
        LIMIT 10
    """).fetchall()

    # Revenue by category
    category_revenue = db.execute("""
        SELECT c.name as category, SUM(oi.quantity * oi.price) as revenue,
               COUNT(DISTINCT o.id) as orders
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        JOIN categories c ON p.category_id = c.id
        JOIN orders o ON oi.order_id = o.id
        GROUP BY c.id
    """).fetchall()

    # Order status breakdown
    status_breakdown = db.execute("""
        SELECT status, COUNT(*) as count FROM orders GROUP BY status
    """).fetchall()

    # Recent 30 days stats
    recent_stats = db.execute("""
        SELECT
            COUNT(*) as orders_30d,
            COALESCE(SUM(total_amount), 0) as revenue_30d,
            COALESCE(AVG(total_amount), 0) as avg_order_value
        FROM orders
        WHERE created_at >= date('now', '-30 days')
    """).fetchone()

    db.close()
    return jsonify({
        'monthly_revenue': [dict(m) for m in monthly_revenue],
        'top_products': [dict(p) for p in top_products],
        'category_revenue': [dict(c) for c in category_revenue],
        'status_breakdown': [dict(s) for s in status_breakdown],
        'recent_stats': dict(recent_stats)
    })


# =============================================
# ADMIN — CATEGORY MANAGEMENT
# =============================================
@app.route('/api/admin/categories', methods=['GET'])
@admin_required
def admin_list_categories():
    db = get_db()
    cats = db.execute("""
        SELECT c.*, COUNT(p.id) as product_count
        FROM categories c LEFT JOIN products p ON c.id = p.category_id
        GROUP BY c.id ORDER BY c.id
    """).fetchall()
    db.close()
    return jsonify([dict(c) for c in cats])


@app.route('/api/admin/categories', methods=['POST'])
@admin_required
def admin_add_category():
    data = request.json
    name = data.get('name', '').strip()
    slug = data.get('slug', '').strip()
    description = data.get('description', '').strip()
    if not name or not slug:
        return jsonify({'error': 'Name and slug required'}), 400
    db = get_db()
    try:
        db.execute("INSERT INTO categories (name, slug, description) VALUES (?,?,?)",
                   (name, slug, description))
        db.commit()
        return jsonify({'message': 'Category added'}), 201
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Category slug already exists'}), 409
    finally:
        db.close()


@app.route('/api/admin/categories/<int:cid>', methods=['PUT'])
@admin_required
def admin_update_category(cid):
    data = request.json
    db = get_db()
    db.execute("UPDATE categories SET name=?, slug=?, description=? WHERE id=?",
               (data['name'], data['slug'], data.get('description', ''), cid))
    db.commit()
    db.close()
    return jsonify({'message': 'Category updated'})


@app.route('/api/admin/categories/<int:cid>', methods=['DELETE'])
@admin_required
def admin_delete_category(cid):
    db = get_db()
    count = db.execute("SELECT COUNT(*) FROM products WHERE category_id = ?", (cid,)).fetchone()[0]
    if count > 0:
        db.close()
        return jsonify({'error': f'Cannot delete: {count} products in this category'}), 400
    db.execute("DELETE FROM categories WHERE id = ?", (cid,))
    db.commit()
    db.close()
    return jsonify({'message': 'Category deleted'})


# =============================================
# ADMIN — ORDER DETAILS
# =============================================
@app.route('/api/admin/orders/<int:oid>', methods=['GET'])
@admin_required
def admin_order_detail(oid):
    db = get_db()
    order = db.execute(
        "SELECT o.*, u.username, u.email as user_email FROM orders o LEFT JOIN users u ON o.user_id = u.id WHERE o.id = ?",
        (oid,)
    ).fetchone()
    if not order:
        db.close()
        return jsonify({'error': 'Order not found'}), 404
    od = dict(order)
    items = db.execute(
        "SELECT oi.*, p.name, p.image_url, p.slug FROM order_items oi JOIN products p ON oi.product_id = p.id WHERE oi.order_id = ?",
        (oid,)
    ).fetchall()
    od['items'] = [dict(i) for i in items]
    db.close()
    return jsonify(od)


# =============================================
# ADMIN — BULK STOCK UPDATE
# =============================================
@app.route('/api/admin/products/bulk-stock', methods=['PUT'])
@admin_required
def admin_bulk_stock():
    data = request.json
    updates = data.get('updates', [])
    db = get_db()
    for item in updates:
        db.execute("UPDATE products SET stock = ? WHERE id = ?",
                   (item['stock'], item['id']))
    db.commit()
    db.close()
    return jsonify({'message': f'{len(updates)} products updated'})


# =============================================
# CHATBOT
# =============================================
@app.route('/api/chatbot', methods=['POST'])
def chatbot():
    data = request.json
    msg = data.get('message', '').lower().strip()

    # Simple rule-based chatbot
    responses = {
        'hi': "Hello! Welcome to Eleganza! 👋 How can I help you today?",
        'hello': "Hi there! Welcome to Eleganza! How can I assist you with your formal wear needs?",
        'help': "I can help you with:\n• Finding products 🔍\n• Size guide 📏\n• Order status 📦\n• Returns & exchanges 🔄\n• Shipping info 🚚\n• Coupon codes 🎫\nJust ask!",
        'size': "📏 Our Size Guide:\n• XS: Chest 34-36\"\n• S: Chest 36-38\"\n• M: Chest 38-40\"\n• L: Chest 40-42\"\n• XL: Chest 42-44\"\n• XXL: Chest 44-46\"\n\nFor shoes: We use US sizing (7-12).\nNeed help choosing? Tell me your measurements!",
        'shipping': "🚚 Shipping Information:\n• Standard: 5-7 business days (Free over ₹500)\n• Express: 2-3 business days (₹99)\n• Next Day: ₹199\n\nAll orders include tracking!",
        'return': "🔄 Our Return Policy:\n• 30-day hassle-free returns\n• Items must be unworn with tags\n• Free return shipping on defective items\n• Refund processed in 5-7 business days",
        'coupon': "🎫 Try these coupon codes:\n• WELCOME10 — 10% off (min ₹50)\n• ELEGANZA20 — 20% off (min ₹100)\n• FORMAL15 — 15% off (min ₹75)\nApply at checkout!",
        'suit': "🤵 We have amazing suits! Check out:\n• Classic Black Tuxedo — ₹299.99\n• Navy Blue Business Suit — ₹249.99\n• Charcoal Grey Suit — ₹279.99\n\nVisit our Men's section to see all!",
        'dress': "👗 Our dresses are stunning! Popular picks:\n• Elegant Evening Gown — ₹350\n• Cocktail Party Dress — ₹180\n• Red Satin Gown — ₹389.99\n\nCheck the Women's section for more!",
        'wedding': "💒 For weddings, we recommend:\n• Men: Classic Black Tuxedo or Charcoal Grey Suit\n• Women: Ivory Formal Gown or Champagne Wrap Dress\n• Accessories: Pearl Necklace Set, Silver Cufflinks\n\nNeed help building a complete look?",
        'payment': "💳 We accept:\n• Credit/Debit Cards (Visa, MasterCard)\n• UPI\n• Net Banking\n• Cash on Delivery\n\nAll transactions are 100% secure!",
        'contact': "📞 Contact Us:\n• Email: support@eleganza.com\n• Phone: +91 1800-ELEGANZA\n• Hours: Mon-Sat, 9am-8pm IST\n\nOr use our Contact page to send a message!",
    }

    # Check for keyword matches
    response = "I'm Ella, your Eleganza style assistant! 🌟 I can help with products, sizing, shipping, returns, and more. Try asking about 'suits', 'dresses', 'size guide', 'shipping', or 'coupons'!"

    for key, val in responses.items():
        if key in msg:
            response = val
            break

    # Product search
    if 'find' in msg or 'search' in msg or 'looking for' in msg:
        db = get_db()
        search_term = msg.replace('find', '').replace('search', '').replace('looking for', '').strip()
        products = db.execute("SELECT name, price FROM products WHERE name LIKE ? LIMIT 5",
                              (f'%{search_term}%',)).fetchall()
        db.close()
        if products:
            response = "🔍 Here's what I found:\n"
            for p in products:
                response += f"• {p['name']} — ₹{p['price']}\n"
        else:
            response = f"I couldn't find products matching '{search_term}'. Try browsing our shop page!"

    return jsonify({'response': response})


# =============================================
# ERROR HANDLERS
# =============================================
ERROR_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }} | Eleganza</title>
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700&family=Lato:wght@300;400;700&display=swap" rel="stylesheet">
    <style>
        * { margin:0; padding:0; box-sizing:border-box; }
        body { background:#0f0f1a; color:#e8e6e3; font-family:'Lato',sans-serif; display:flex; align-items:center; justify-content:center; min-height:100vh; text-align:center; }
        .error-container { padding:3rem; }
        .error-code { font-family:'Playfair Display',serif; font-size:8rem; font-weight:700; background:linear-gradient(135deg,#c4a747,#d4b757,#b8952e); -webkit-background-clip:text; -webkit-text-fill-color:transparent; line-height:1; }
        .error-title { font-family:'Playfair Display',serif; font-size:2rem; margin:1rem 0; }
        .error-msg { color:#a0a0a0; font-size:1.1rem; margin-bottom:2rem; max-width:500px; }
        .error-btn { display:inline-block; padding:14px 40px; background:#c4a747; color:#0f0f1a; text-decoration:none; font-weight:700; text-transform:uppercase; letter-spacing:2px; border-radius:4px; transition:all .3s; }
        .error-btn:hover { background:#d4b757; transform:translateY(-2px); box-shadow:0 6px 20px rgba(196,167,71,.3); }
        .error-decor { margin-top:3rem; color:#333; font-size:.8rem; letter-spacing:3px; text-transform:uppercase; }
    </style>
</head>
<body>
    <div class="error-container">
        <div class="error-code">{{ code }}</div>
        <h1 class="error-title">{{ title }}</h1>
        <p class="error-msg">{{ message }}</p>
        <a href="/" class="error-btn">Back to Store</a>
        <div class="error-decor">— Eleganza Formal Wear —</div>
    </div>
</body>
</html>
'''


@app.errorhandler(404)
def page_not_found(e):
    # If it's an API request, return JSON
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Endpoint not found'}), 404
    return render_template_string(ERROR_TEMPLATE,
        code=404, title='Page Not Found',
        message='The page you are looking for doesn\'t exist or has been moved. Let\'s get you back to our beautiful collection.'), 404


@app.errorhandler(500)
def internal_error(e):
    app.logger.error(f'Server Error: {e}')
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Internal server error'}), 500
    return render_template_string(ERROR_TEMPLATE,
        code=500, title='Server Error',
        message='Something went wrong on our end. Please try again later or contact support.'), 500


@app.errorhandler(403)
def forbidden(e):
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Forbidden'}), 403
    return render_template_string(ERROR_TEMPLATE,
        code=403, title='Access Denied',
        message='You don\'t have permission to access this page. Please login with the correct credentials.'), 403


# =============================================
# RUN SERVER
# =============================================
if __name__ == '__main__':
    if not os.path.exists(DATABASE):
        init_db()

    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', '1') == '1'

    print("\n" + "=" * 52)
    print("  *  ELEGANZA - Formal Wear E-Commerce Store  *")
    print("=" * 52)
    print(f"\n  URL:   http://127.0.0.1:{port}")
    print(f"  Mode:  {'Development' if debug else 'Production'}")
    print("  Admin: admin / admin123")
    print("  Test:  testuser / test123")
    print("=" * 52 + "\n")

    webbrowser.open(f'http://127.0.0.1:{port}')
    app.run(debug=debug, port=port, host='0.0.0.0')
