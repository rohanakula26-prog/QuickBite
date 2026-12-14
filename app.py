from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3, hashlib, os
from functools import wraps
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = os.environ.get("QUICKBITE_SECRET", "change-this-demo-secret")
DB = os.path.join(os.path.dirname(__file__), "quickbite.db")

RESTAURANTS = [
    {"id": 1, "name": "Spice Garden", "cuisine": "North Indian", "dish": "Paneer Roll, Butter Naan", "rating": 4.5, "delivery": "25-35 min"},
    {"id": 2, "name": "South Treat", "cuisine": "South Indian", "dish": "Masala Dosa, Idli", "rating": 4.4, "delivery": "20-30 min"},
    {"id": 3, "name": "Pizza Corner", "cuisine": "Italian", "dish": "Margherita Pizza, Pasta", "rating": 4.2, "delivery": "30-40 min"},
    {"id": 4, "name": "Biryani House", "cuisine": "Biryani", "dish": "Chicken Biryani, Veg Biryani", "rating": 4.6, "delivery": "30-40 min"},
]
MENU = [
    {"id": 1, "restaurant_id": 1, "restaurant": "Spice Garden", "name": "Paneer Roll", "price": 120},
    {"id": 2, "restaurant_id": 1, "restaurant": "Spice Garden", "name": "Butter Naan", "price": 45},
    {"id": 3, "restaurant_id": 2, "restaurant": "South Treat", "name": "Masala Dosa", "price": 90},
    {"id": 4, "restaurant_id": 2, "restaurant": "South Treat", "name": "Idli (2 pcs)", "price": 50},
    {"id": 5, "restaurant_id": 3, "restaurant": "Pizza Corner", "name": "Margherita Pizza", "price": 220},
    {"id": 6, "restaurant_id": 3, "restaurant": "Pizza Corner", "name": "White Sauce Pasta", "price": 180},
    {"id": 7, "restaurant_id": 4, "restaurant": "Biryani House", "name": "Veg Biryani", "price": 160},
    {"id": 8, "restaurant_id": 4, "restaurant": "Biryani House", "name": "Chicken Biryani", "price": 240},
]
COUPONS = {"WELCOME10": 10, "QUICK20": 20}

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT DEFAULT 'customer'
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            restaurant TEXT NOT NULL, items TEXT NOT NULL, subtotal REAL NOT NULL,
            discount REAL NOT NULL, total REAL NOT NULL, address TEXT NOT NULL,
            status TEXT NOT NULL, payment_status TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            restaurant TEXT NOT NULL, rating INTEGER NOT NULL, comment TEXT
        );
        """)
        # Demo restaurant account: restaurant@quickbite.test / restaurant123
        exists = con.execute("SELECT id FROM users WHERE email=?", ("restaurant@quickbite.test",)).fetchone()
        if not exists:
            con.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                        ("Restaurant Staff", "restaurant@quickbite.test",
                         hashlib.sha256("restaurant123".encode()).hexdigest(), "restaurant"))

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in first.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def current_user():
    if not session.get("user_id"):
        return None
    with connect() as con:
        return con.execute("SELECT id,name,email,role FROM users WHERE id=?", (session["user_id"],)).fetchone()

@app.context_processor
def inject_user():
    return {"current_user": current_user(), "cart_count": sum(session.get("cart", {}).values())}

@app.route("/")
def index():
    q = request.args.get("q", "").strip().lower()
    restaurants = RESTAURANTS
    if q:
        restaurants = [r for r in RESTAURANTS if q in r["name"].lower() or q in r["cuisine"].lower() or q in r["dish"].lower()]
    return render_template("index.html", restaurants=restaurants, menu=MENU, query=q)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name, email, password = request.form.get("name","").strip(), request.form.get("email","").strip().lower(), request.form.get("password","")
        if not name or not email or len(password) < 6:
            flash("Enter all details. Password must have at least 6 characters.", "danger")
            return render_template("register.html")
        try:
            with connect() as con:
                con.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                            (name, email, hashlib.sha256(password.encode()).hexdigest()))
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("This email is already registered.", "danger")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email, password = request.form.get("email","").strip().lower(), request.form.get("password","")
        with connect() as con:
            user = con.execute("SELECT * FROM users WHERE email=? AND password=?",
                (email, hashlib.sha256(password.encode()).hexdigest())).fetchone()
        if user:
            session["user_id"] = user["id"]
            session["cart"] = {}
            flash("Welcome to QuickBite!", "success")
            return redirect(url_for("restaurant_orders") if user["role"] == "restaurant" else url_for("index"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have logged out.", "info")
    return redirect(url_for("index"))

@app.route("/add/<int:item_id>", methods=["POST"])
def add_to_cart(item_id):
    item = next((x for x in MENU if x["id"] == item_id), None)
    if not item:
        flash("Food item not found.", "danger")
        return redirect(url_for("index"))
    cart = session.get("cart", {})
    cart[str(item_id)] = cart.get(str(item_id), 0) + 1
    session["cart"] = cart
    flash(item["name"] + " added to cart.", "success")
    return redirect(request.referrer or url_for("index"))

@app.route("/cart")
def cart():
    cart_data, subtotal = [], 0
    for key, qty in session.get("cart", {}).items():
        item = next((x for x in MENU if x["id"] == int(key)), None)
        if item:
            line = item["price"] * qty
            subtotal += line
            cart_data.append({**item, "qty": qty, "line_total": line})
    return render_template("cart.html", items=cart_data, subtotal=subtotal)

@app.route("/cart/change/<int:item_id>", methods=["POST"])
def change_cart(item_id):
    cart = session.get("cart", {})
    key = str(item_id)
    action = request.form.get("action")
    if key in cart:
        if action == "remove" or cart[key] <= 1:
            cart.pop(key, None)
        else:
            cart[key] -= 1
    session["cart"] = cart
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    cart_items, subtotal = [], 0
    for key, qty in session.get("cart", {}).items():
        item = next((x for x in MENU if x["id"] == int(key)), None)
        if item:
            subtotal += item["price"] * qty
            cart_items.append((item, qty))
    if not cart_items:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("index"))
    if len({x[0]["restaurant_id"] for x in cart_items}) > 1:
        flash("For this demo, order from one restaurant at a time. Remove items from other restaurants.", "warning")
        return redirect(url_for("cart"))
    if request.method == "POST":
        address = request.form.get("address","").strip()
        coupon = request.form.get("coupon","").strip().upper()
        payment_result = request.form.get("payment_result", "success")
        if not address:
            flash("Please enter a delivery address.", "danger")
            return redirect(url_for("checkout"))
        discount_percent = COUPONS.get(coupon, 0)
        if coupon and not discount_percent:
            flash("Invalid coupon. Try WELCOME10 or QUICK20.", "danger")
            return redirect(url_for("checkout"))
        discount = round(subtotal * discount_percent / 100, 2)
        total = round(subtotal - discount + 30, 2)
        if payment_result == "fail":
            flash("Demo payment failed. No order was created and your cart is محفوظ.".replace("محفوظ","kept"), "danger")
            return redirect(url_for("cart"))
        restaurant = cart_items[0][0]["restaurant"]
        item_text = ", ".join(f"{item['name']} x {qty}" for item, qty in cart_items)
        with connect() as con:
            cur = con.execute("""INSERT INTO orders(user_id,restaurant,items,subtotal,discount,total,address,status,payment_status,created_at)
                VALUES(?,?,?,?,?,?,?,?,?,?)""",
                (session["user_id"], restaurant, item_text, subtotal, discount, total, address,
                 "PLACED", "DEMO_SUCCESS", datetime.now().strftime("%Y-%m-%d %H:%M")))
            order_id = cur.lastrowid
        session["cart"] = {}
        return redirect(url_for("order_detail", order_id=order_id))
    return render_template("checkout.html", subtotal=subtotal, coupons=COUPONS)

@app.route("/order/<int:order_id>")
@login_required
def order_detail(order_id):
    with connect() as con:
        order = con.execute("SELECT * FROM orders WHERE id=? AND user_id=?", (order_id, session["user_id"])).fetchone()
    if not order and current_user()["role"] == "restaurant":
        with connect() as con:
            order = con.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
    if not order:
        flash("Order not found.", "danger")
        return redirect(url_for("index"))
    eta = (datetime.strptime(order["created_at"], "%Y-%m-%d %H:%M") + timedelta(minutes=35)).strftime("%I:%M %p")
    return render_template("order.html", order=order, eta=eta)

@app.route("/restaurant/orders")
@login_required
def restaurant_orders():
    if current_user()["role"] != "restaurant":
        flash("Restaurant staff login required.", "warning")
        return redirect(url_for("index"))
    with connect() as con:
        orders = con.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    return render_template("restaurant.html", orders=orders)

@app.route("/restaurant/order/<int:order_id>/<decision>", methods=["POST"])
@login_required
def decide_order(order_id, decision):
    if current_user()["role"] != "restaurant" or decision not in ("accept", "reject"):
        flash("You are not allowed to perform this action.", "danger")
        return redirect(url_for("index"))
    status = "ACCEPTED" if decision == "accept" else "REJECTED"
    with connect() as con:
        con.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
    flash(f"Order #{order_id} {status.lower()}.", "success")
    return redirect(url_for("restaurant_orders"))

@app.route("/track/<int:order_id>")
@login_required
def track(order_id):
    with connect() as con:
        order = con.execute("SELECT * FROM orders WHERE id=? AND user_id=?", (order_id, session["user_id"])).fetchone()
    if not order:
        flash("Order not found.", "danger")
        return redirect(url_for("index"))
    return render_template("track.html", order=order)

@app.route("/api/track/<int:order_id>")
@login_required
def track_data(order_id):
    with connect() as con:
        order = con.execute("SELECT status,created_at FROM orders WHERE id=? AND user_id=?", (order_id, session["user_id"])).fetchone()
    if not order:
        return jsonify({"error":"Not found"}), 404
    stages = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"]
    status = order["status"]
    progress = stages.index(status) if status in stages else 0
    return jsonify({"status": status, "progress": progress, "message": "Demo tracking status. Real GPS integration is not configured."})

@app.route("/review/<int:order_id>", methods=["POST"])
@login_required
def review(order_id):
    rating = request.form.get("rating", type=int)
    comment = request.form.get("comment","").strip()
    with connect() as con:
        order = con.execute("SELECT restaurant FROM orders WHERE id=? AND user_id=?", (order_id, session["user_id"])).fetchone()
        if not order or rating not in range(1, 6):
            flash("Please select a rating from 1 to 5.", "danger")
        else:
            con.execute("INSERT INTO reviews(user_id,restaurant,rating,comment) VALUES(?,?,?,?)",
                        (session["user_id"], order["restaurant"], rating, comment))
            flash("Thank you for your feedback!", "success")
    return redirect(url_for("order_detail", order_id=order_id))

@app.route("/health")
def health():
    return {"app": "QuickBite", "status": "running"}

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
