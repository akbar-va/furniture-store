# Atelier Oak — Flask Furniture Store

A clean, lightweight Python Flask web application for browsing furniture products across **Sofas**, **Beds**, **Tables**, and **Chairs**.

## Features

- **Product Catalog (`/`):** Displays furniture cards with product photos, names, prices, materials, and category badges.
- **Category Filtering & Search:** Filter by `Sofas`, `Beds`, `Tables`, `Chairs`, or search by keyword.
- **Product Detail Page (`/product/<id>`):** Shows full product specifications, dimensions, materials, and related items.
- **Session Shopping Cart (`/cart`):** Add items, update quantities, remove items, and view automatic subtotal/shipping estimates.

## Getting Started

1. Install Flask (if not already installed):
   ```powershell
   pip install -r requirements.txt
   ```

2. Run the application:
   ```powershell
   python app.py
   ```

3. Open your browser at `http://127.0.0.1:5000`.
