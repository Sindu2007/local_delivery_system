from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "local_delivery_secret"
def init_db():

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    # Users Table
    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        phone TEXT,
        password TEXT,
        role TEXT
    )
    """)

    # Orders Table
    c.execute("""
    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name TEXT,
        phone TEXT,
        address TEXT,
        distance REAL,
        delivery_charge REAL,
        status TEXT DEFAULT 'Pending'
    )
    """)

    # Order Items Table
    c.execute("""
    CREATE TABLE IF NOT EXISTS order_items(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        product_name TEXT,
        quantity INTEGER
    )
    """)
    c.execute("""
    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name TEXT,
        phone TEXT,
        address TEXT,
        distance REAL,
        delivery_charge REAL,
        status TEXT DEFAULT 'Pending'
    )
    """)

    conn.commit()
    conn.close()

init_db()
@app.route('/')
def home():
    return render_template('index.html')
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']
        role = request.form['role']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        c.execute("""
        INSERT INTO users
        (name,email,phone,password,role)
        VALUES (?,?,?,?,?)
        """,
        (name,email,phone,password,role))

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('register.html')
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        c.execute("""
        SELECT * FROM users
        WHERE email=? AND password=?
        """,
        (email,password))

        user = c.fetchone()

        conn.close()

        if user:

            session['user_id'] = user[0]
            session['name'] = user[1]
            session['role'] = user[5]

            return redirect('/dashboard')

        return "Invalid Login"

    return render_template('login.html')
@app.route('/dashboard')
def dashboard():

    if 'name' not in session:
        return redirect('/login')

    return render_template(
        'dashboard.html',
        name=session['name'],
        role=session['role']
    )
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')
@app.route('/order', methods=['GET', 'POST'])
def order():

    if request.method == 'POST':

        customer = request.form['customer']
        phone = request.form['phone']
        address = request.form['address']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        # Temporary values
        distance = 5
        delivery_charge = 20 + (distance * 5)

        c.execute("""
        INSERT INTO orders
        (customer_name,phone,address,distance,delivery_charge)
        VALUES (?,?,?,?,?)
        """,
        (customer, phone, address,
        distance, delivery_charge))

        order_id = c.lastrowid

        products = []

        for i in range(1, 16):  # 15 products

            product = request.form.get(f'product{i}')
            qty = request.form.get(f'qty{i}')

            if product and qty:
             products.append((product, qty))
        
        for product, qty in products:

            if product and qty:

                c.execute("""
                INSERT INTO order_items
                (order_id,product_name,quantity)
                VALUES (?,?,?)
                """,
                (order_id,product,qty))

        conn.commit()
        conn.close()

        return "Order Placed Successfully"

    return render_template('order.html')
@app.route('/shop')
def shop():

    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row

    c = conn.cursor()

    c.execute("SELECT * FROM orders")
    orders = c.fetchall()

    order_data = []

    for order in orders:

        c.execute("""
        SELECT * FROM order_items
        WHERE order_id=?
        """, (order['id'],))

        items = c.fetchall()

        total_qty = 0

        for item in items:
            total_qty += item['quantity']

        order_data.append({
            "order": order,
            "items": items,
            "total_qty": total_qty
        })

    conn.close()

    return render_template(
        'shop.html',
        order_data=order_data
    )
@app.route('/admin')
def admin():

    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row

    c = conn.cursor()

    c.execute("SELECT * FROM users")
    users = c.fetchall()

    c.execute("SELECT * FROM orders")
    orders = c.fetchall()

    conn.close()

    return render_template(
        'admin.html',
        users=users,
        orders=orders
    )
@app.route('/update_status/<int:order_id>/<status>')
def update_status(order_id, status):

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("""
    UPDATE orders
    SET status=?
    WHERE id=?
    """,
    (status, order_id))

    conn.commit()
    conn.close()

    return redirect('/shop')

if __name__ == '__main__':
    app.run(debug=True)