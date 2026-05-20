from flask import Flask, render_template, request, redirect, url_for
from urllib.parse import quote
from menu_data import MENU_ITEMS

app = Flask(__name__)

CART = []
ORDERS = []


@app.route("/")
def home():

    total = sum(item["price"] * item["quantity"] for item in CART)

    categories = []

    for item in MENU_ITEMS:
        if item["category"] not in categories:
            categories.append(item["category"])

    return render_template(
        "index.html",
        menu_items=MENU_ITEMS,
        cart=CART,
        total=total,
        categories=categories
    )


@app.route("/add-to-cart", methods=["POST"])
def add_to_cart():

    item_id = int(request.form["item_id"])

    menu_item = next(
        (item for item in MENU_ITEMS if item["id"] == item_id),
        None
    )

    if menu_item is None:
        return "Item not found", 404

    for cart_item in CART:

        if cart_item["id"] == item_id:

            cart_item["quantity"] += 1

            return redirect(url_for("home") + "#menu")

    CART.append({
        "id": menu_item["id"],
        "name": menu_item["name"],
        "price": menu_item["price"],
        "quantity": 1
    })

    return redirect(url_for("home") + "#menu")


@app.route("/increase/<int:item_id>")
def increase(item_id):

    for item in CART:

        if item["id"] == item_id:

            item["quantity"] += 1

            break

    return redirect(url_for("home") + "#menu")


@app.route("/decrease/<int:item_id>")
def decrease(item_id):

    for item in CART:

        if item["id"] == item_id:

            item["quantity"] -= 1

            if item["quantity"] <= 0:
                CART.remove(item)

            break

    return redirect(url_for("home") + "#menu")


@app.route("/checkout", methods=["POST"])
def checkout():

    if len(CART) == 0:
        return redirect(url_for("home"))

    customer_name = request.form["customer_name"]
    phone = request.form["phone"]
    address = request.form["address"]

    total = sum(item["price"] * item["quantity"] for item in CART)

    order = {
        "customer_name": customer_name,
        "phone": phone,
        "address": address,
        "items": CART.copy(),
        "total": total,
        "status": "Pending"
    }

    ORDERS.append(order)

    message = f"🍽️ NEW MOZAIK ORDER\n\n"

    message += f"👤 Name: {customer_name}\n"
    message += f"📞 Phone: {phone}\n"
    message += f"📍 Address: {address}\n\n"

    message += "🛒 ITEMS:\n"

    for item in CART:
        message += f"- {item['name']} x {item['quantity']}\n"

    message += f"\n Total: ${total}"

    encoded_message = quote(message)

    CART.clear()

    whatsapp_number = "96103682218"

    whatsapp_url = (
        f"https://wa.me/{whatsapp_number}"
        f"?text={encoded_message}"
    )

    return redirect(whatsapp_url)


ADMIN_PASSWORD = "@Argentina95#1894"


@app.route("/mozaik-admin-2026", methods=["GET", "POST"])
def admin():

    if request.method == "POST":
        password = request.form["password"]

        if password == ADMIN_PASSWORD:
            return render_template("admin.html", orders=ORDERS)

        return "Wrong password"

    return """
    <form method="POST">
        <input type="password" name="password" placeholder="Admin Password" required>
        <button type="submit">Login</button>
    </form>
    """
@app.route("/reservation")
def reservation_page():

    return render_template(
        "reservation.html"
    )
@app.route("/reserve", methods=["POST"])
def reserve():

    name = request.form["name"]
    phone = request.form["phone"]
    date = request.form["date"]
    time = request.form["time"]
    guests = request.form["guests"]

    message = "📅 NEW MOZAIK RESERVATION\n\n"
    message += f" Name: {name}\n"
    message += f" Phone: {phone}\n"
    message += f" Date: {date}\n"
    message += f" Time: {time}\n"
    message += f" Guests: {guests}"
    message += f" Description: {request.form['description']}\n"

    encoded_message = quote(message)

    whatsapp_number = "96103682218"

    whatsapp_url = (
        f"https://wa.me/{whatsapp_number}"
        f"?text={encoded_message}"
    )

    return redirect(whatsapp_url)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)