from flask import Flask, render_template, request, redirect, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "supersecretkey"

conn = sqlite3.connect("students.db", check_same_thread=False)
cursor = conn.cursor()

# Tables
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    course TEXT
)
""")
conn.commit()

# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            return redirect("/login")
        except:
            return "User already exists ❌"

    return render_template("register.html")

# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        cursor.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cursor.fetchone()

        if user and check_password_hash(user[2], password):
            session["user"] = username
            return redirect("/")
        else:
            return "Invalid Credentials ❌"

    return render_template("login.html")

# LOGOUT
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

# HOME
@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login")

    search = request.args.get("search", "")
    page = int(request.args.get("page", 1))
    per_page = 5
    offset = (page - 1) * per_page

    if search:
        cursor.execute("SELECT COUNT(*) FROM Students WHERE name LIKE ? OR course LIKE ?",
                       ('%' + search + '%', '%' + search + '%'))
    else:
        cursor.execute("SELECT COUNT(*) FROM Students")

    total = cursor.fetchone()[0]
    total_pages = (total + per_page - 1) // per_page

    if search:
        cursor.execute("SELECT * FROM Students WHERE name LIKE ? OR course LIKE ? LIMIT ? OFFSET ?",
                       ('%' + search + '%', '%' + search + '%', per_page, offset))
    else:
        cursor.execute("SELECT * FROM Students LIMIT ? OFFSET ?", (per_page, offset))

    students = cursor.fetchall()

    return render_template("index.html", students=students, page=page, total_pages=total_pages, search=search, user=session["user"])

# ADD
@app.route("/add", methods=["POST"])
def add_student():
    if "user" not in session:
        return redirect("/login")

    cursor.execute("INSERT INTO Students (name, age, course) VALUES (?, ?, ?)",
                   (request.form["name"], request.form["age"], request.form["course"]))
    conn.commit()
    return redirect("/")

# DELETE
@app.route("/delete/<int:id>")
def delete_student(id):
    if "user" not in session:
        return redirect("/login")

    cursor.execute("DELETE FROM Students WHERE id=?", (id,))
    conn.commit()
    return redirect("/")

# EDIT
@app.route("/edit/<int:id>")
def edit_student(id):
    if "user" not in session:
        return redirect("/login")

    cursor.execute("SELECT * FROM Students WHERE id=?", (id,))
    student = cursor.fetchone()
    return render_template("edit.html", student=student)

# UPDATE
@app.route("/update/<int:id>", methods=["POST"])
def update_student(id):
    if "user" not in session:
        return redirect("/login")

    cursor.execute("UPDATE Students SET name=?, age=?, course=? WHERE id=?",
                   (request.form["name"], request.form["age"], request.form["course"], id))
    conn.commit()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)