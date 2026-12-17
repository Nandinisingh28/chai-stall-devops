
import os
from flask import Flask, request, redirect, render_template_string
from pymongo import MongoClient

app = Flask(__name__)

client = MongoClient(
    os.getenv("MONGO_URI", "mongodb://localhost:27017/"),
    serverSelectionTimeoutMS=3000
)

db = client["chai_stall"]

MENU = {
    "Masala Chai": 20,
    "Ginger Chai": 25,
    "Cardamom Chai": 30,
    "Chocolate Chai": 40
}

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Chai Stall</title>
<style>
body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: linear-gradient(#0009, #0009),
    url('https://images.unsplash.com/photo-1544787219-7f47ccb76574?auto=format&fit=crop&w=1920&q=80')
    center/cover fixed;
    background-color: #38251c;
    color: white;
    text-align: center;
}
header {
    background: #38251c;
    padding: 25px;
}
h1 { font-size: 42px; margin: 0; }
.container {
    max-width: 850px;
    margin: 30px auto;
}
.menu {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 15px;
}
.card {
    background: #fff8eb;
    color: #38251c;
    padding: 25px;
    border-radius: 12px;
    width: 180px;
}
button {
    background: #8b4513;
    color: white;
    padding: 12px 20px;
    border: none;
    border-radius: 6px;
    cursor: pointer;
}
.orders {
    background: #fff8eb;
    color: #38251c;
    padding: 20px;
    margin: 25px;
    border-radius: 12px;
}
.status { color: #a8ffb0; }
</style>
</head>
<body>
<header>
    <h1>Chai Stall</h1>
    <p>Freshly brewed. Perfectly served.</p>
</header>
<div class="container">
    <p class="status">Database Status: {{ status }}</p>
    <h2>Our Menu</h2>
    <div class="menu">
    {% for item, price in menu.items() %}
        <div class="card">
            <h3>{{ item }}</h3>
            <p>Rs. {{ price }}</p>
            <form action="/order" method="POST">
                <input type="hidden" name="item" value="{{ item }}">
                <button type="submit">Order Now</button>
            </form>
        </div>
    {% endfor %}
    </div>
    <div class="orders">
        <h2>Customer Orders</h2>
        {% for order in orders %}
            <p>{{ order.item }} - Rs. {{ order.price }}</p>
        {% else %}
            <p>No orders placed yet.</p>
        {% endfor %}
    </div>
</div>
</body>
</html>
"""

@app.route("/")
def home():
    try:
        client.admin.command("ping")
        orders = list(db.orders.find())
        status = "Connected"
    except Exception:
        orders = []
        status = "Disconnected"

    return render_template_string(
        HTML, menu=MENU, orders=orders, status=status
    )

@app.route("/order", methods=["POST"])
def order():
    item = request.form.get("item")
    if item in MENU:
        db.orders.insert_one({
            "item": item,
            "price": MENU[item]
        })
    return redirect("/")

@app.route("/health")
def health():
    try:
        client.admin.command("ping")
        return {"status": "healthy", "database": "connected"}
    except Exception:
        return {"status": "unhealthy", "database": "disconnected"}, 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
