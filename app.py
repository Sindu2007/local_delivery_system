from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

# Create Database
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute('''
    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name TEXT,
        product_name TEXT,
        weight REAL,
        distance REAL,
        delivery_fee REAL
    )
    ''')

    conn.commit()
    conn.close()

init_db()

# Home Page
@app.route('/')
def home():
    return render_template('index.html')

# Customer Order Page
@app.route('/order', methods=['GET', 'POST'])
def order():

    if request.method == 'POST':

        customer = request.form['customer']
        product = request.form['product']
        weight = float(request.form['weight'])
        distance = float(request.form['distance'])

        # Delivery Fee Calculation
        fee = 20

        if distance > 3:
            fee += (distance - 3) * 5

        if weight > 2 and weight <= 5:
            fee += 10
        elif weight > 5:
            fee += 20

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        c.execute('''
        INSERT INTO orders
        (customer_name, product_name, weight, distance, delivery_fee)
        VALUES (?, ?, ?, ?, ?)
        ''', (customer, product, weight, distance, fee))

        conn.commit()
        conn.close()

        return f"Order Placed Successfully! Delivery Fee = ₹{fee}"

    return render_template('order.html')

# Shop View
@app.route('/shop')
def shop():

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT * FROM orders")
    orders = c.fetchall()

    conn.close()

    return render_template('shop.html', orders=orders)

# Admin View
@app.route('/admin')
def admin():

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT * FROM orders")
    orders = c.fetchall()

    conn.close()

    return render_template('admin.html', orders=orders)

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=5000)