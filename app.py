
from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)
DB_NAME = "locker.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS locker (
            id INTEGER PRIMARY KEY,
            status TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute(
        "INSERT OR IGNORE INTO locker (id, status) VALUES (1, 'Secure')"
    )
    conn.commit()
    conn.close()

@app.route("/")
def home():
    conn = sqlite3.connect(DB_NAME)
    data = conn.execute(
        "SELECT status, updated_at FROM locker WHERE id=1"
    ).fetchone()
    conn.close()
    return render_template(
        "index.html", status=data[0], updated=data[1]
    )

@app.route("/update", methods=["POST"])
def update():
    status = request.form.get("status")
    if status in ["Secure", "Open", "Alert"]:
        conn = sqlite3.connect(DB_NAME)
        conn.execute(
            "UPDATE locker SET status=?, updated_at=CURRENT_TIMESTAMP WHERE id=1",
            (status,)
        )
        conn.commit()
        conn.close()
    return redirect(url_for("home"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
