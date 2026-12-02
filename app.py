import os
from flask import Flask, abort, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "atelier-oak-dev-secret-key")

CATEGORIES = ["Sofas", "Beds", "Tables", "Chairs"]

PRODUCTS = [
    {
        "id": 1,
        "name": "Nordic Linen 3-Seater Sofa",
        "category": "Sofas",
        "price": 899,
        "image": "images/sofa-nordic.svg",
        "material": "Belgian Linen & Solid White Oak",
        "dimensions": "218 cm W x 92 cm D x 78 cm H",
        "badge": "Bestseller",
        "description": (
            "Designed for relaxed everyday living, the Nordic Linen Sofa pairs "
            "breathable oatmeal upholstery with tapered solid oak legs and plush, "
            "supportive cushions."
        ),
    },
    {
        "id": 2,
        "name": "Velvet Chesterfield Sofa",
        "category": "Sofas",
        "price": 1299,
        "image": "images/sofa-velvet.svg",
        "material": "Performance Emerald Velvet & Brushed Brass",
        "dimensions": "228 cm W x 96 cm D x 76 cm H",
        "badge": "Statement Piece",
        "description": (
            "Deep diamond button tufting and rolled arms meet jewel-toned velvet "
            "and slender brass legs for a timeless centerpiece in any living room."
        ),
    },
    {
        "id": 3,
        "name": "Oak Platform Queen Bed",
        "category": "Beds",
        "price": 1149,
        "image": "images/bed-oak.svg",
        "material": "Kiln-Dried European Oak",
        "dimensions": "168 cm W x 214 cm L x 98 cm H",
        "badge": "Bestseller",
        "description": (
            "Clean architectural lines and a gently angled slatted headboard make "
            "this solid oak queen bed frame a calm, grounding anchor for the bedroom."
        ),
    },
    {
        "id": 4,
        "name": "Upholstered Tufted King Bed",
        "category": "Beds",
        "price": 1499,
        "image": "images/bed-tufted.svg",
        "material": "Woven Charcoal Wool-Blend & Hardwood Frame",
        "dimensions": "202 cm W x 218 cm L x 116 cm H",
        "badge": "New Arrival",
        "description": (
            "Generously padded wingback-inspired headboard upholstered in soft "
            "charcoal fabric with subtle tufting for comfortable late-night reading."
        ),
    },
    {
        "id": 5,
        "name": "Solid Walnut Dining Table",
        "category": "Tables",
        "price": 799,
        "image": "images/table-dining.svg",
        "material": "American Black Walnut with Matte Oil Finish",
        "dimensions": "180 cm L x 90 cm W x 75 cm H",
        "badge": "Handcrafted",
        "description": (
            "Seats six comfortably around a richly grained walnut tabletop with "
            "chamfered edges and splayed mid-century legs."
        ),
    },
    {
        "id": 6,
        "name": "Marble Top Coffee Table",
        "category": "Tables",
        "price": 449,
        "image": "images/table-coffee.svg",
        "material": "Honed Carrara Marble & Walnut Base",
        "dimensions": "90 cm Dia x 38 cm H",
        "badge": "New Arrival",
        "description": (
            "Natural veining on a honed round marble top rests atop an interlocking "
            "sculptural walnut base that elevates compact and spacious lounges alike."
        ),
    },
    {
        "id": 7,
        "name": "Mid-Century Lounge Armchair",
        "category": "Chairs",
        "price": 389,
        "image": "images/chair-lounge.svg",
        "material": "Full-Grain Cognac Leather & Walnut Frame",
        "dimensions": "72 cm W x 78 cm D x 76 cm H",
        "badge": "Bestseller",
        "description": (
            "Supple cognac leather cushions cradled by a sculpted walnut frame "
            "deliver ergonomic support and warm patina over years of use."
        ),
    },
    {
        "id": 8,
        "name": "Woven Rattan Dining Chair",
        "category": "Chairs",
        "price": 229,
        "image": "images/chair-rattan.svg",
        "material": "Natural Beechwood & Hand-Woven Cane",
        "dimensions": "52 cm W x 54 cm D x 80 cm H",
        "badge": "Lightweight",
        "description": (
            "Airy woven rattan seat and steam-bent curved backrest bring organic "
            "texture and effortless Scandinavian charm to dining spaces."
        ),
    },
]

PRODUCTS_BY_ID = {product["id"]: product for product in PRODUCTS}


@app.template_filter("currency")
def format_currency(amount: float) -> str:
    """Format numeric prices as USD currency."""
    if float(amount).is_integer():
        return f"${int(amount):,}"
    return f"${amount:,.2f}"


@app.context_processor
def inject_store_context() -> dict:
    """Provide global categories and cart count to all templates."""
    cart = session.get("cart", {})
    cart_count = sum(cart.values())
    return {
        "categories": CATEGORIES,
        "cart_count": cart_count,
    }


@app.route("/")
def index():
    """Render the furniture catalog with optional category and search filtering."""
    selected_category = request.args.get("category", "").strip()
    search_query = request.args.get("q", "").strip()

    if selected_category not in CATEGORIES:
        selected_category = ""

    filtered_products = PRODUCTS
    if selected_category:
        filtered_products = [
            p for p in filtered_products if p["category"] == selected_category
        ]

    if search_query:
        needle = search_query.lower()
        filtered_products = [
            p
            for p in filtered_products
            if needle in p["name"].lower()
            or needle in p["category"].lower()
            or needle in p["material"].lower()
            or needle in p["description"].lower()
        ]

    category_counts = {
        cat: sum(1 for p in PRODUCTS if p["category"] == cat) for cat in CATEGORIES
    }

    return render_template(
        "index.html",
        products=filtered_products,
        total_products=len(PRODUCTS),
        category_counts=category_counts,
        active_category=selected_category,
        search_query=search_query,
    )


@app.route("/product/<int:product_id>")
def product_detail(product_id: int):
    """Render detailed view for a single furniture item."""
    product = PRODUCTS_BY_ID.get(product_id)
    if product is None:
        abort(404)

    related_products = [
        p
        for p in PRODUCTS
        if p["category"] == product["category"] and p["id"] != product_id
    ]
    return render_template(
        "product.html",
        product=product,
        related_products=related_products,
    )


@app.route("/cart")
def cart_view():
    """Render the shopping cart summary."""
    cart = session.get("cart", {})
    items = []
    subtotal = 0

    for pid_str, quantity in cart.items():
        product = PRODUCTS_BY_ID.get(int(pid_str))
        if product and quantity > 0:
            line_total = product["price"] * quantity
            subtotal += line_total
            items.append(
                {
                    "product": product,
                    "quantity": quantity,
                    "line_total": line_total,
                }
            )

    shipping = 0 if (subtotal == 0 or subtotal >= 1000) else 49
    total = subtotal + shipping

    return render_template(
        "cart.html",
        items=items,
        subtotal=subtotal,
        shipping=shipping,
        total=total,
    )


@app.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id: int):
    """Add one unit of a furniture product to the session cart."""
    if product_id not in PRODUCTS_BY_ID:
        abort(404)

    cart = session.get("cart", {})
    key = str(product_id)
    cart[key] = cart.get(key, 0) + 1
    session["cart"] = cart
    session.modified = True

    next_url = request.form.get("next") or url_for("cart_view")
    return redirect(next_url)


@app.route("/cart/update/<int:product_id>", methods=["POST"])
def update_cart(product_id: int):
    """Update quantity for a product in the session cart."""
    if product_id not in PRODUCTS_BY_ID:
        abort(404)

    try:
        quantity = int(request.form.get("quantity", 1))
    except ValueError:
        quantity = 1

    cart = session.get("cart", {})
    key = str(product_id)
    if quantity <= 0:
        cart.pop(key, None)
    else:
        cart[key] = min(quantity, 20)

    session["cart"] = cart
    session.modified = True
    return redirect(url_for("cart_view"))


@app.route("/cart/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id: int):
    """Remove a product from the session cart."""
    cart = session.get("cart", {})
    cart.pop(str(product_id), None)
    session["cart"] = cart
    session.modified = True
    return redirect(url_for("cart_view"))


@app.route("/cart/clear", methods=["POST"])
def clear_cart():
    """Remove all items from the session cart."""
    session.pop("cart", None)
    return redirect(url_for("cart_view"))


@app.errorhandler(404)
def page_not_found(_error):
    """Render friendly 404 page."""
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
