import os, json, re, sqlite3, secrets, time, hmac
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-this-secret")
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "tingu_mingu.db"))

# Demo OTP mode: generates a short-lived code locally; no SMS provider or paid service is used.

RESTAURANTS = [
    {"id": 1, "photo": "annapoorna-idli.jpg", "name": "Murugan Idli Shop", "cuisine": "South Indian", "rating": "4.8", "time": "20–30 min", "delivery": 25, "emoji": "🍛", "description": "Soft idlis, crispy dosas and classic tiffin.", "tag": "Bestseller", "color": "peach"},
    {"id": 2, "photo": "burger-junction.jpg", "name": "Burger King", "cuisine": "Burgers & Fast Food", "rating": "4.7", "time": "25–35 min", "delivery": 30, "emoji": "", "description": "Flame-grilled burgers, fries and quick bites.", "tag": "Popular", "color": "pink"},
    {"id": 3, "photo": "tingu-pizza.jpg", "name": "Domino's Pizza", "cuisine": "Pizza & Pasta", "rating": "4.6", "time": "30–40 min", "delivery": 35, "emoji": "", "description": "Hand-tossed pizzas, pasta, garlic bread and lava cake.", "tag": "Trending", "color": "yellow"},
    {"id": 4, "photo": "dragon-wok.jpg", "name": "Mainland China", "cuisine": "Chinese & Asian", "rating": "4.5", "time": "25–35 min", "delivery": 30, "emoji": "🥡", "description": "Indo-Chinese noodles, fried rice and wok favourites.", "tag": "Chef's pick", "color": "mint"},
    {"id": 5, "photo": "mehfil-tandoor.jpg", "name": "Rolls Mania", "cuisine": "Rolls & Wraps", "rating": "4.5", "time": "20–30 min", "delivery": 25, "emoji": "🌯", "description": "Kathi rolls, wraps and quick bites.", "tag": "Quick bites", "color": "lavender"},
    {"id": 6, "photo": "sweet-tooth.jpg", "name": "Theobroma", "cuisine": "Desserts & Drinks", "rating": "4.9", "time": "20–30 min", "delivery": 20, "emoji": "🍰", "description": "Cakes, brownies, waffles and thick shakes.", "tag": "Top rated", "color": "blue"},
    {"id": 7, "photo": "chennai-biryani.jpg", "name": "Dindigul Thalappakatti", "cuisine": "Biryani & North Indian", "rating": "4.8", "time": "30–40 min", "delivery": 35, "emoji": "🍲", "description": "Aromatic dum biryani and chicken starters.", "tag": "Must try", "color": "peach"},
    {"id": 8, "photo": "green-bowl.jpg", "name": "Eat.fit", "cuisine": "Healthy & Salads", "rating": "4.4", "time": "20–30 min", "delivery": 25, "emoji": "🥗", "description": "Fresh salads, power bowls and healthy drinks.", "tag": "Fresh pick", "color": "mint"},
]

MENU = {
1: [
(101,"Ghee Podi Idli","Soft idlis tossed in ghee and podi",89,"🥥","Veg"),(102,"Classic Masala Dosa","Golden dosa with potato masala",99,"🥞","Veg"),(103,"Mysore Masala Dosa","Spicy Mysore chutney and potato filling",119,"🥞","Veg"),(104,"Mini Tiffin","Idli, vada, pongal and kesari",149,"🍱","Veg"),(105,"South Indian Meals","Rice, sambar, rasam, poriyal and curd",179,"🍛","Veg"),(106,"Paneer Fried Rice","Wok tossed rice with paneer",169,"🍚","Veg"),(107,"Medu Vada (2 pcs)","Crispy outside, fluffy inside",69,"🍩","Veg"),(108,"Filter Coffee","Traditional degree filter coffee",49,"☕","Veg")],
2: [
(201,"Classic Veg Burger","Crispy patty, lettuce and house sauce",129,"🍔","Veg"),(202,"Double Cheese Burger","Two cheesy layers and a toasted bun",179,"🍔","Veg"),(203,"Crispy Chicken Burger","Crunchy chicken with creamy sauce",199,"🍔","Non-veg"),(204,"Peri Peri Fries","Crispy fries with peri peri seasoning",99,"🍟","Veg"),(205,"Loaded Cheese Fries","Fries covered in cheese sauce",139,"🍟","Veg"),(206,"Paneer Wrap","Spiced paneer with fresh vegetables",149,"🌯","Veg"),(207,"Cold Coffee","Chilled coffee with creamy milk",99,"🥤","Veg"),(208,"Brownie Sundae","Chocolate brownie and vanilla scoop",129,"🍨","Veg")],
3: [
(301,"Margherita","Classic tomato, basil and mozzarella",219,"🍕","Veg"),(302,"Farmhouse","Loaded with fresh vegetables",299,"🍕","Veg"),(303,"Paneer Tikka Pizza","Tandoori paneer and capsicum",329,"🍕","Veg"),(304,"BBQ Chicken Pizza","Smoky BBQ chicken and onion",359,"🍕","Non-veg"),(305,"Garlic Bread","Toasted bread with garlic butter",119,"🥖","Veg"),(306,"Cheese Burst Pizza","Extra cheesy golden crust",349,"🍕","Veg"),(307,"Pasta Alfredo","Creamy white sauce pasta",229,"🍝","Veg"),(308,"Choco Lava Cake","Warm cake with chocolate centre",109,"🍫","Veg")],
4: [
(401,"Veg Hakka Noodles","Street-style wok tossed noodles",159,"🍜","Veg"),(402,"Chilli Paneer","Paneer tossed in spicy Indo-Chinese sauce",189,"🌶️","Veg"),(403,"Schezwan Fried Rice","Spicy rice with vegetables",169,"🍚","Veg"),(404,"Chicken Manchurian","Crispy chicken in tangy sauce",219,"🍗","Non-veg"),(405,"Spring Rolls","Crispy vegetable rolls",119,"🥢","Veg"),(406,"Dragon Chicken","Fiery, crunchy chicken bites",239,"🍗","Non-veg"),(407,"Veg Momos","Steamed dumplings with dip",129,"🥟","Veg"),(408,"Chocolate Bubble Tea","Iced chocolate tea with pearls",139,"🧋","Veg")],
5: [
(501,"Paneer Kathi Roll","Paneer tikka wrapped in flaky paratha",159,"🌯","Veg"),(502,"Classic Egg Roll","Egg, onion and house chutney",119,"🌯","Non-veg"),(503,"Chicken Tikka Roll","Juicy chicken tikka with mint mayo",189,"🌯","Non-veg"),(504,"Falafel Wrap","Falafel, hummus and crunchy veggies",149,"🥙","Veg"),(505,"Peri Peri Paneer Wrap","Spicy paneer with creamy dressing",169,"🌯","Veg"),(506,"Cheese Corn Sandwich","Toasted sandwich with corn and cheese",129,"🥪","Veg"),(507,"Masala Lemonade","Fresh lime with a masala twist",69,"🍋","Veg"),(508,"Potato Wedges","Seasoned golden wedges",89,"🥔","Veg")],
6: [
(601,"Chocolate Truffle Cake","Rich chocolate layers",149,"🍰","Veg"),(602,"Red Velvet Pastry","Velvety cake with cream cheese",139,"🧁","Veg"),(603,"Choco Lava Cake","Warm gooey chocolate centre",119,"🍫","Veg"),(604,"Classic Cheesecake","Creamy baked cheesecake",179,"🍰","Veg"),(605,"Brownie with Ice Cream","Warm brownie and vanilla scoop",159,"🍨","Veg"),(606,"Belgian Waffle","Crisp waffle with chocolate",169,"🧇","Veg"),(607,"Mango Milkshake","Thick seasonal mango shake",129,"🥭","Veg"),(608,"Oreo Thick Shake","Cookies blended with ice cream",149,"🥤","Veg")],
7: [
(701,"Veg Dum Biryani","Aromatic basmati and vegetables",189,"🍲","Veg"),(702,"Paneer Biryani","Paneer tikka layered with fragrant rice",229,"🍛","Veg"),(703,"Chicken Dum Biryani","Classic slow-cooked chicken biryani",269,"🍗","Non-veg"),(704,"Mutton Biryani","Tender mutton with aromatic rice",329,"🍖","Non-veg"),(705,"Chicken 65","Spicy fried chicken bites",199,"🍗","Non-veg"),(706,"Butter Naan (2 pcs)","Soft tandoor baked naan",69,"🫓","Veg"),(707,"Paneer Butter Masala","Paneer in creamy tomato gravy",219,"🥘","Veg"),(708,"Gulab Jamun (2 pcs)","Warm syrup-soaked sweet",69,"🍮","Veg")],
8: [
(801,"Rainbow Salad Bowl","Fresh seasonal vegetables",149,"🥗","Veg"),(802,"Paneer Protein Bowl","Paneer, grains and greens",199,"🥙","Veg"),(803,"Grilled Chicken Bowl","Grilled chicken, rice and greens",229,"🍗","Non-veg"),(804,"Avocado Toast","Sourdough with smashed avocado",189,"🥑","Veg"),(805,"Fruit & Yogurt Bowl","Fresh fruit with creamy yogurt",159,"🍓","Veg"),(806,"Quinoa Power Bowl","Quinoa, chickpeas and vegetables",219,"🥗","Veg"),(807,"Green Detox Juice","Refreshing greens and apple",99,"🥬","Veg"),(808,"Peanut Butter Smoothie","Banana and peanut butter blend",139,"🥤","Veg")]
}

def get_db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with get_db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT, customer_name TEXT, phone TEXT, email TEXT,
        address TEXT, landmark TEXT, restaurant TEXT, items TEXT, subtotal REAL, delivery_fee REAL,
        tax REAL, total REAL, payment_method TEXT, payment_status TEXT, order_status TEXT, created_at TEXT)""")

def find_restaurant(rid):
    return next((r for r in RESTAURANTS if r["id"] == rid), None)

def find_food(fid):
    for rid, foods in MENU.items():
        for f in foods:
            if f[0] == fid:
                return {"id":f[0],"name":f[1],"description":f[2],"price":f[3],"emoji":f[4],"type":f[5]}, rid
    return None, None

def cart_data():
    cart = session.get("cart", {})
    rows, subtotal = [], 0
    for fid, qty in cart.items():
        food, rid = find_food(int(fid))
        if food and qty > 0:
            line = food["price"] * qty
            rows.append({**food, "quantity":qty, "line_total":line, "restaurant_id":rid})
            subtotal += line
    return rows, subtotal

@app.context_processor
def common():
    return {"cart_count":sum(session.get("cart",{}).values()), "currency":"₹"}

@app.route("/")
def home():
    q = request.args.get("q","").strip().lower()
    category = request.args.get("category","")
    restaurants = [r for r in RESTAURANTS if (not q or q in r["name"].lower() or q in r["cuisine"].lower()) and (not category or category.lower() in r["cuisine"].lower())]
    return render_template("home.html", restaurants=restaurants, q=q, category=category)

@app.route("/restaurant/<int:rid>")
def restaurant(rid):
    r = find_restaurant(rid)
    if not r: return redirect(url_for("home"))
    foods = MENU[rid]
    q = request.args.get("q","").lower()
    kind = request.args.get("kind","")
    filtered = [dict(id=f[0],name=f[1],description=f[2],price=f[3],type=f[5]) for i,f in enumerate(foods) if (not q or q in f[1].lower() or q in f[2].lower()) and (not kind or f[5]==kind)]
    return render_template("menu.html", restaurant=r, foods=filtered, q=q, kind=kind)

@app.post("/cart/add")
def add():
    fid = request.form.get("food_id", type=int)
    qty = request.form.get("quantity", 1, type=int)
    food, rid = find_food(fid or -1)
    if not food or not qty or qty < 1 or qty > 30:
        flash("Please select a valid quantity.", "error")
        return redirect(url_for("home"))
    cart = session.get("cart", {})
    # Keep one restaurant per order, as requested by typical restaurant ordering flows.
    current_rids = {find_food(int(k))[1] for k in cart if find_food(int(k))[0]}
    if current_rids and rid not in current_rids:
        flash("Your cart contains items from another restaurant. Place that order or clear your cart first.", "error")
        return redirect(url_for("cart"))
    cart[str(fid)] = min(30, cart.get(str(fid),0) + qty)
    session["cart"] = cart
    flash(food["name"] + " added to your cart!", "success")
    return redirect(request.referrer or url_for("restaurant", rid=rid))

@app.route("/cart")
def cart():
    rows, subtotal = cart_data()
    return render_template("cart.html", rows=rows, subtotal=subtotal, delivery=0 if not rows else 30, tax=round(subtotal*.05,2), total=round(subtotal + (0 if not rows else 30) + subtotal*.05,2))

@app.post("/cart/update")
def update_cart():
    fid = request.form.get("food_id")
    qty = request.form.get("quantity", type=int)
    cart = session.get("cart",{})
    if fid in cart:
        if not qty or qty <= 0: cart.pop(fid,None)
        else: cart[fid] = min(qty,30)
    session["cart"] = cart
    return redirect(url_for("cart"))

@app.post("/cart/clear")
def clear_cart():
    session.pop("cart",None)
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["GET","POST"])
def checkout():
    rows, subtotal = cart_data()
    if not rows:
        flash("Your cart is empty.", "error")
        return redirect(url_for("home"))
    rid = rows[0]["restaurant_id"]
    restaurant = find_restaurant(rid)
    delivery = restaurant["delivery"]
    tax = round(subtotal*.05,2)
    total = round(subtotal+delivery+tax,2)
    if request.method == "POST":
        data = {k:request.form.get(k,"").strip() for k in ["name","phone","email","address","landmark","payment"]}
        if not all(data[k] for k in ["name","phone","address","payment"]):
            flash("Please fill in your name, phone, address and payment method.", "error")
        elif not re.fullmatch(r"\+?[1-9]\d{9,14}", data["phone"].replace(" ","").replace("-","")):
            flash("Enter a valid phone number with country code, e.g. +919876543210.", "error")
        elif data["payment"] not in ["Cash on Delivery","Online payment"]:
            flash("Choose a valid payment method.", "error")
        else:
            session["pending_order"] = {"data":data,"items":rows,"subtotal":subtotal,"delivery":delivery,"tax":tax,"total":total,"restaurant":restaurant["name"]}
            if data["payment"] == "Online payment":
                # This is a clearly labelled demo OTP, not phone/SMS verification.
                demo_code = f"{secrets.randbelow(1_000_000):06d}"
                session["demo_otp"] = {"code": demo_code, "created_at": time.time(), "attempts": 0}
                return redirect(url_for("verify_otp"))
            return place_order("Cash on Delivery", "Pay on delivery")
    return render_template("checkout.html", rows=rows, subtotal=subtotal, delivery=delivery, tax=tax, total=total, restaurant=restaurant, formdata={})

@app.route("/verify-otp", methods=["GET","POST"])
def verify_otp():
    pending = session.get("pending_order")
    otp_state = session.get("demo_otp")
    if not pending or pending["data"]["payment"] != "Online payment" or not otp_state:
        return redirect(url_for("home"))

    # Demo codes expire after five minutes and allow at most five attempts.
    expired = time.time() - otp_state.get("created_at", 0) > 300
    if expired:
        session.pop("demo_otp", None)
        flash("Your demo code expired. Please return to checkout and try again.", "error")
        return redirect(url_for("checkout"))

    if request.method == "POST":
        code = request.form.get("otp", "").strip()
        otp_state["attempts"] = otp_state.get("attempts", 0) + 1
        session["demo_otp"] = otp_state
        if otp_state["attempts"] > 5:
            session.pop("demo_otp", None)
            flash("Too many incorrect attempts. Please start checkout again.", "error")
            return redirect(url_for("checkout"))
        if hmac.compare_digest(code, otp_state["code"]):
            session.pop("demo_otp", None)
            return place_order("Online payment (demo)", "Demo OTP verified - no payment collected")
        flash("That demo code is incorrect. Please try again.", "error")

    return render_template("otp.html", phone=pending["data"]["phone"], demo_code=otp_state["code"], expires_in=5)

def place_order(method, payment_status):
    p = session.get("pending_order")
    if not p: return redirect(url_for("home"))
    d = p["data"]
    item_text = json.dumps([{"name":x["name"],"quantity":x["quantity"],"price":x["price"],"line_total":x["line_total"]} for x in p["items"]])
    with get_db() as con:
        cur = con.execute("""INSERT INTO orders(customer_name,phone,email,address,landmark,restaurant,items,subtotal,delivery_fee,tax,total,payment_method,payment_status,order_status,created_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (d["name"],d["phone"],d["email"],d["address"],d["landmark"],p["restaurant"],item_text,p["subtotal"],p["delivery"],p["tax"],p["total"],method,payment_status,"Order received",datetime.now().isoformat(timespec="minutes")))
        oid = cur.lastrowid
    session.pop("cart",None)
    session.pop("pending_order",None)
    return redirect(url_for("confirmation", oid=oid))

@app.route("/confirmation/<int:oid>")
def confirmation(oid):
    with get_db() as con: order = con.execute("SELECT * FROM orders WHERE id=?",(oid,)).fetchone()
    if not order: return redirect(url_for("home"))
    return render_template("confirmation.html", order=order, items=json.loads(order["items"]))

@app.route("/my-orders", methods=["GET","POST"])
def my_orders():
    orders=[]
    phone=request.values.get("phone","").strip()
    if phone:
        with get_db() as con: orders=con.execute("SELECT * FROM orders WHERE phone=? ORDER BY id DESC LIMIT 20",(phone,)).fetchall()
    return render_template("my_orders.html", orders=orders, phone=phone)

@app.route("/admin/orders")
def admin_orders():
    # Protect this page with a configured admin key before public launch.
    required = os.environ.get("ADMIN_KEY")
    if required and request.args.get("key") != required:
        return "Admin access denied. Configure ADMIN_KEY and open /admin/orders?key=YOUR_KEY", 403
    with get_db() as con: orders=con.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 100").fetchall()
    return render_template("admin.html", orders=orders)

init_db()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)), debug=False)
