
from flask import Flask, request, send_file
import mysql.connector
import os
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date
from html import escape

load_dotenv()

app = Flask(__name__)


# DATABASE CONNECTION

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.getenv("MYSQL_PASSWORD"),
        database="dress"
    )


# HOME PAGE

@app.route("/")
@app.route("/index.html")
def home():
    return send_file("index.html")


# CSS

@app.route("/style.css")
def style():
    return send_file("style.css")


# REGISTER

@app.route("/register.html", methods=["GET", "POST"])
def register():

    if request.method == "GET":
        return send_file("register.html")

    name = request.form.get("name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    password = request.form.get("password")
    confirm = request.form.get("confirm_password")

    if password != confirm:
        return "Passwords do not match!"

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        hashed_password = generate_password_hash(password)

        cursor.execute("""
            INSERT INTO users (name, email, password, phone)
            VALUES (%s, %s, %s, %s)
        """, (name, email, hashed_password, phone))

        connection.commit()

        return """
            <h2>Registration Successful!</h2>
            <a href="/login.html">Login Now</a>
        """

    except mysql.connector.IntegrityError:
        return "This email is already registered."

    finally:
        cursor.close()
        connection.close()


# LOGIN

@app.route("/login.html", methods=["GET", "POST"])
def login():

    if request.method == "GET":
        return send_file("login.html")

    email = request.form.get("email")
    password = request.form.get("password")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        if user and check_password_hash(user["password"], password):
            return """
                <h2>Login Successful!</h2>
                <a href="/outfits.html">Explore Outfits</a>
                <br><br>
                <a href="/my_bookings.html">My Bookings</a>
            """

        return """
            <h2>Invalid Email or Password</h2>
            <a href="/login.html">Try Again</a>
        """

    finally:
        cursor.close()
        connection.close()


# DISPLAY OUTFITS

@app.route("/outfits.html")
def outfits():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM outfits")
        outfit_list = cursor.fetchall()

        html = """
        <html>
        <head>
            <title>DressUp Outfits</title>
            <link rel="stylesheet" href="/style.css">
        </head>
        <body>
            <h1 style="text-align:center;">Available Outfits</h1>
            <div class="outfit-container">
        """

        for item in outfit_list:
            html += f"""
            <div class="outfit-card">
                <h3>{escape(str(item['outfit_name']))}</h3>
                <p>Category: {escape(str(item['category']))}</p>
                <p>Price: ₹{item['price_per_day']} / day</p>
                <p>Status: {escape(str(item['availability']))}</p>
                <a href="/booking.html?outfit={item['outfit_id']}">
                    Book Now
                </a>
            </div>
            """

        html += """
            </div>
            <a href="/my_bookings.html">My Bookings</a>
            <br><br>
            <a href="/">Back Home</a>
        </body>
        </html>
        """

        return html

    finally:
        cursor.close()
        connection.close()


# BOOKING PAGE

@app.route("/booking.html")
def booking_page():
    return send_file("booking.html")


# SAVE BOOKING

@app.route("/book", methods=["POST"])
def book():

    email = request.form.get("email")
    outfit_id = request.form.get("outfit_id")
    rental_date = request.form.get("rental_date")
    return_date = request.form.get("return_date")

    try:
        start = date.fromisoformat(rental_date)
        end = date.fromisoformat(return_date)

        if end < start:
            return "Return date cannot be before rental date."

        if start < date.today():
            return "Rental date cannot be in the past."

    except (ValueError, TypeError):
        return "Please enter valid rental dates."

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT user_id FROM users WHERE email = %s",
            (email,)
        )
        user = cursor.fetchone()

        if not user:
            return "Please register before booking."

        cursor.execute(
            """SELECT price_per_day, availability
               FROM outfits WHERE outfit_id = %s""",
            (outfit_id,)
        )
        outfit = cursor.fetchone()

        if not outfit:
            return "Selected outfit does not exist."

        if outfit["availability"] != "Available":
            return "This outfit is not available."

        days = (end - start).days + 1
        total = days * float(outfit["price_per_day"])

        cursor.execute("""
            INSERT INTO rentals
            (user_id, outfit_id, rental_date, return_date,
             total_amount, status)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            user["user_id"],
            outfit_id,
            rental_date,
            return_date,
            total,
            "Booked"
        ))

        connection.commit()

        return f"""
            <html>
            <body style="text-align:center;font-family:Arial;">
                <h1>Booking Successful!</h1>
                <h2>Total Amount: ₹{total:.2f}</h2>
                <p>Rental Days: {days}</p>
                <p>Status: Booked</p>
                <a href="/my_bookings.html">My Bookings</a>
                <br><br>
                <a href="/outfits.html">Explore Outfits</a>
                <br><br>
                <a href="/">Home</a>
            </body>
            </html>
        """

    finally:
        cursor.close()
        connection.close()


# MY BOOKINGS PAGE

@app.route("/my_bookings.html")
def my_bookings_page():
    return send_file("my_bookings.html")


# BOOKING HISTORY

@app.route("/my-bookings", methods=["GET"])
def my_bookings():

    email = request.args.get("email", "").strip()

    if not email:
        return "Please enter your email."

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT user_id, name FROM users WHERE email = %s",
            (email,)
        )
        user = cursor.fetchone()

        if not user:
            return "No registered account found."

        cursor.execute("""
            SELECT
                rentals.rental_id,
                outfits.outfit_name,
                rentals.rental_date,
                rentals.return_date,
                rentals.total_amount,
                rentals.status
            FROM rentals
            JOIN outfits
            ON rentals.outfit_id = outfits.outfit_id
            WHERE rentals.user_id = %s
            ORDER BY rentals.rental_id DESC
        """, (user["user_id"],))

        bookings = cursor.fetchall()

        html = f"""
        <html>
        <head>
            <title>My Booking History</title>
            <link rel="stylesheet" href="/style.css">
        </head>
        <body style="font-family:Arial;padding:25px;">
            <h1>My Booking History</h1>
            <h3>Welcome, {escape(str(user["name"]))}!</h3>
            <table border="1" cellpadding="12" cellspacing="0">
                <tr>
                    <th>Booking ID</th>
                    <th>Outfit</th>
                    <th>Rental Date</th>
                    <th>Return Date</th>
                    <th>Amount</th>
                    <th>Status</th>
                </tr>
        """

        if bookings:
            for booking in bookings:
                html += f"""
                <tr>
                    <td>{booking['rental_id']}</td>
                    <td>{escape(str(booking['outfit_name']))}</td>
                    <td>{booking['rental_date']}</td>
                    <td>{booking['return_date']}</td>
                    <td>₹{booking['total_amount']}</td>
                    <td>{escape(str(booking['status']))}</td>
                </tr>
                """
        else:
            html += """
            <tr>
                <td colspan="6">No bookings found.</td>
            </tr>
            """

        html += """
            </table>
            <br>
            <a href="/outfits.html">Explore Outfits</a>
            <br><br>
            <a href="/">Home</a>
        </body>
        </html>
        """

        return html

    finally:
        cursor.close()
        connection.close()


# ADMIN DASHBOARD

@app.route("/admin.html")
def admin_dashboard():
    return send_file("admin.html")


# ADMIN - MANAGE OUTFITS

@app.route("/admin-outfits")
def admin_outfits():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM outfits ORDER BY outfit_id")
        outfits_list = cursor.fetchall()

        html = """
        <html>
        <head>
            <title>Manage Outfits - DressUp</title>
            <link rel="stylesheet" href="/style.css">
        </head>
        <body style="font-family:Arial;background:#fff5f8;padding:25px;">

        <h1 style="text-align:center;color:#b94e7c;">
            Manage Outfits
        </h1>

        <div style="background:white;padding:25px;border-radius:12px;">
        <table border="1" cellpadding="12" cellspacing="0" width="100%">
        <tr>
            <th>ID</th>
            <th>Outfit Name</th>
            <th>Category</th>
            <th>Price Per Day</th>
            <th>Availability</th>
            <th>Action</th>
        </tr>
        """

        for item in outfits_list:
            html += f"""
            <tr>
                <td>{item['outfit_id']}</td>
                <td>{escape(str(item['outfit_name']))}</td>
                <td>{escape(str(item['category']))}</td>
                <td>₹{item['price_per_day']}</td>
                <td>{escape(str(item['availability']))}</td>
                <td>
                    <form action="/delete-outfit/{item['outfit_id']}"
                          method="POST"
                          onsubmit="return confirm('Delete this outfit?');">
                        <button type="submit">Delete</button>
                    </form>
                </td>
            </tr>
            """

        html += """
        </table>
        <br>
        <a href="/admin.html">Back to Admin Dashboard</a>
        </div>
        </body>
        </html>
        """

        return html

    finally:
        cursor.close()
        connection.close()


# DELETE OUTFIT

@app.route("/delete-outfit/<int:outfit_id>", methods=["POST"])
def delete_outfit(outfit_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM outfits WHERE outfit_id = %s",
            (outfit_id,)
        )

        connection.commit()

        return """
            <h2>Outfit deleted successfully!</h2>
            <a href="/admin-outfits">Back to Manage Outfits</a>
        """

    except mysql.connector.Error:
        connection.rollback()
        return """
            <h2>Unable to delete this outfit.</h2>
            <p>It may have an existing booking record.</p>
            <a href="/admin-outfits">Go Back</a>
        """

    finally:
        cursor.close()
        connection.close()


# RUN APPLICATION

if __name__ == "__main__":
    app.run(debug=True)
