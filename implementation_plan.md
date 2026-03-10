# Formal Wear E-Commerce Project Implementation Plan

## 1. Tech Stack
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (ES6+).
  - *Justification*: Provides maximum control over performance and styling without the overhead of heavy frameworks. Ensures a solid understanding of core web technologies.
- **Backend**: Python (Flask).
  - *Justification*: Lightweight, easy to set up, and excellent for rapid API development. Perfect for educational purposes and MVP constraints.
- **Database**: SQLite.
  - *Justification*: Serverless, zero-configuration, and built into Python. Ideal for prototypes and small-to-medium scale applications.
- **Hosting**: Localhost for development (deployable to PythonAnywhere or Heroku).

## 2. Design & UX
- **Visual Style**: "Modern Luxury".
  - **Colors**: Deep Midnight Blue (`#1a1a2e`), Gold Accent (`#c4a747`), White Smoke (`#f5f5f5`), Dark Slate Gray (`#2f4f4f`).
  - **Typography**: Headings: *Playfair Display* (Serif); Body: *Lato* or *Roboto* (Sans-serif).
  - **Layout**: Clean grid-based layouts, plenty of whitespace, high-quality imagery focus.
- **Responsive**: Mobile-first CSS Grid/Flexbox design.
- **Accessibility**: ARIA labels, semantic HTML tags, WCAG 2.1 AA contrast compliance.

## 3. Data Model (SQLite Schema)
- **Users**: `id`, `username`, `email`, `password_hash`, `role` (customer/admin).
- **Categories**: `id`, `name`, `slug`, `description`.
- **Products**: `id`, `name`, `slug`, `description`, `price`, `category_id`, `image_url`, `stock`.
- **Orders**: `id`, `user_id`, `status` (pending, paid, shipped), `total_price`, `created_at`.
- **OrderItems**: `id`, `order_id`, `product_id`, `quantity`, `price`.
- **Cart**: (Managed in-session or local storage for MVP, optional DB sync).

## 4. MVP Scope & Modules
1.  **Product Catalog**: View all products, filter by category/price.
2.  **Product Details**: View single product info.
3.  **Shopping Cart**: Add/remove items, update quantity (Client-side + API validation).
4.  **Checkout**: Simple form to create an Order record.
5.  **Admin**: Basic route to add products (secured by simple auth).

## 5. Non-Functional
- **Security**: Parameterized SQL queries (prevent injection), basic password hashing (bcrypt/hashlib), CORS handling.
- **SEO**: Semantic tags, dynamic meta descriptions (future scope).

## 6. Project Structure
```
/college project 2026
├── /server
│   ├── app.py           # Main Flask application
│   ├── database.py      # Database connection & queries
│   ├── schema.sql       # Database schema
│   └── /static          # Uploaded images (optional)
├── /client
│   ├── index.html       # Home page
│   ├── shop.html        # Product listing
│   ├── product.html     # Product details
│   ├── cart.html        # Cart & Checkout
│   ├── /css
│   │   └── style.css    # Global styles
│   ├── /js
│   │   ├── api.js       # API interactions
│   │   └── app.js       # UI logic
│   └── /assets          # Images/Icons
├── setup_db.py          # Script to init DB
└── requirements.txt     # Python dependencies
```
