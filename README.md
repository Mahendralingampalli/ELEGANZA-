# 🎩 Eleganza — Premium Formal Wear E-Commerce

A full-stack e-commerce platform specializing in premium formal wear for men and women. Built with HTML/CSS/JS frontend and Python Flask backend.

![Python](https://img.shields.io/badge/Python-3.8+-blue) ![Flask](https://img.shields.io/badge/Flask-3.0-green) ![SQLite](https://img.shields.io/badge/Database-SQLite-orange) ![License](https://img.shields.io/badge/License-MIT-yellow)

---

## ✨ Features

### 🛍️ Customer Features
- **Product Catalog** — Browse 40+ premium formal wear items with search, filter & sort
- **Product Details** — High-res images, size selection, reviews & ratings
- **Shopping Cart** — Add/remove items, size selection, quantity management
- **Checkout** — Complete order flow with coupon support
- **User Authentication** — Login, register, profile management
- **Wishlist** — Save favorite items for later
- **Order Tracking** — View order history and status
- **AI Chatbot** — Style assistant "Ella" for sizing & recommendations
- **Dark Mode** — Toggle between light and dark themes
- **Responsive Design** — Works perfectly on mobile, tablet & desktop

### 🔧 Admin Panel (`/admin.html`)
- **Dashboard** — Stats overview (products, orders, revenue, users, reviews, messages)
- **Analytics** — Monthly revenue charts, top products, category breakdowns
- **Products** — Full CRUD with image preview, category selection, stock management
- **Categories** — Add, edit, delete categories with product count tracking
- **Orders** — View orders, update status, detailed order modal with item breakdown
- **Users** — List users, promote/demote roles, delete users
- **Coupons** — Create, activate/deactivate, delete discount codes
- **Reviews** — Moderate and delete reviews
- **Messages** — View contact form submissions, mark read, delete

### 🔐 Security
- **Werkzeug Password Hashing** — pbkdf2:sha256 with automatic legacy hash upgrade
- **Environment Variables** — Secrets stored in `.env` file
- **HTTP-only Session Cookies** — Protected against XSS
- **CORS Configuration** — Controlled cross-origin access
- **Admin Route Protection** — `@admin_required` decorator on all admin endpoints
- **Custom Error Pages** — Branded 404, 403, 500 error pages

### 🎨 UI/UX
- **Premium Dark Theme** — Elegant gold & dark color scheme
- **Smooth Page Transitions** — Fade animations between pages
- **Skeleton Loaders** — Loading placeholders for better perceived performance
- **Toast Notifications** — Non-intrusive success/error feedback
- **Scroll to Top** — Floating button for long pages
- **Lazy Loading Images** — Improved page load performance
- **SEO Optimized** — Meta descriptions, Open Graph tags, structured data, favicon

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Setup

```bash
# 1. Clone the repository
git clone <repo-url>
cd "college project 2026"

# 2. Create virtual environment
cd server
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment (optional)
# Edit server/.env to change SECRET_KEY for production

# 5. Run the server
python app.py
```

The server will start at **http://127.0.0.1:5000** and automatically open in your browser.

### Default Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin123` |
| Customer | `testuser` | `test123` |

---

## 📁 Project Structure

```
college project 2026/
├── client/                  # Frontend
│   ├── index.html           # Homepage with hero slideshow
│   ├── shop.html            # Product catalog with filters
│   ├── product.html         # Product detail page
│   ├── cart.html             # Shopping cart & checkout
│   ├── admin.html            # Admin dashboard
│   ├── about.html            # About page
│   ├── contact.html          # Contact form
│   ├── orders.html           # Order history
│   ├── wishlist.html         # Saved items
│   ├── style.css             # Global styles
│   ├── script.js             # Frontend logic
│   └── manifest.json         # PWA manifest
├── server/                  # Backend
│   ├── app.py               # Flask application (all API routes)
│   ├── schema.sql            # Database schema & seed data
│   ├── requirements.txt      # Python dependencies
│   ├── .env                  # Environment variables (not in git)
│   └── store.db              # SQLite database (auto-created)
├── .gitignore
└── README.md
```

---

## 🔌 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/logout` | Logout |
| GET | `/api/auth/check` | Check auth status |
| GET | `/api/auth/profile` | Get profile |
| PUT | `/api/auth/profile` | Update profile |

### Products
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products` | List products (with filters, search, pagination) |
| GET | `/api/products/<id>` | Product details with reviews |

### Orders & Cart
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/orders` | Place order |
| GET | `/api/orders` | Get user orders |
| POST | `/api/coupons/validate` | Validate coupon |

### Admin (requires admin login)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/admin/dashboard` | Dashboard stats |
| GET | `/api/admin/analytics` | Revenue charts & reports |
| GET/POST | `/api/admin/products` | List/add products |
| PUT/DELETE | `/api/admin/products/<id>` | Update/delete product |
| GET/POST | `/api/admin/categories` | List/add categories |
| PUT/DELETE | `/api/admin/categories/<id>` | Update/delete category |
| GET | `/api/admin/orders` | List all orders |
| GET/PUT | `/api/admin/orders/<id>` | View/update order |
| GET | `/api/admin/users` | List users |
| PUT | `/api/admin/users/<id>/role` | Change user role |
| DELETE | `/api/admin/users/<id>` | Delete user |
| GET/POST | `/api/admin/coupons` | List/add coupons |
| PUT/DELETE | `/api/admin/coupons/<id>` | Update/delete coupon |
| GET | `/api/admin/reviews` | List reviews |
| DELETE | `/api/admin/reviews/<id>` | Delete review |
| GET | `/api/admin/messages` | List messages |
| PUT | `/api/admin/messages/<id>/read` | Mark message read |
| DELETE | `/api/admin/messages/<id>` | Delete message |

---

## 🛡️ Security Notes

- Change the `SECRET_KEY` in `server/.env` before deploying
- The app auto-upgrades old SHA-256 password hashes to pbkdf2:sha256 on login
- SQLite is for development only — use PostgreSQL for production
- HTTPS should be enforced in production (via reverse proxy)

---

## 📝 License

MIT License — © 2026 Eleganza Formal Wear
