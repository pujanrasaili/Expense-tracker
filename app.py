from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB = "expenses.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        amount REAL NOT NULL,
        category TEXT NOT NULL,
        date TEXT NOT NULL,
        note TEXT
    )''')
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    conn = get_db()
    category = request.args.get("category", "All")
    if category != "All":
        expenses = conn.execute("SELECT * FROM expenses WHERE category=? ORDER BY date DESC", (category,)).fetchall()
    else:
        expenses = conn.execute("SELECT * FROM expenses ORDER BY date DESC").fetchall()
    total = conn.execute("SELECT SUM(amount) FROM expenses").fetchone()[0] or 0
    monthly = conn.execute("SELECT SUM(amount) FROM expenses WHERE strftime('%Y-%m', date) = strftime('%Y-%m', 'now')").fetchone()[0] or 0
    categories = conn.execute("SELECT DISTINCT category FROM expenses").fetchall()
    conn.close()
    return render_template("index.html", expenses=expenses, total=total, monthly=monthly, categories=categories, selected=category)

@app.route("/add", methods=["POST"])
def add():
    title = request.form["title"]
    amount = float(request.form["amount"])
    category = request.form["category"]
    date = request.form["date"]
    note = request.form.get("note", "")
    conn = get_db()
    conn.execute("INSERT INTO expenses (title, amount, category, date, note) VALUES (?, ?, ?, ?, ?)",
                 (title, amount, category, date, note))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

@app.route("/delete/<int:id>")
def delete(id):
    conn = get_db()
    conn.execute("DELETE FROM expenses WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)