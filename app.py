
from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime
import sqlite3

app = Flask(__name__)
app.secret_key = "locker_demo_secret_2026"

DATABASE = "locker.db"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "1234"


# Database connection
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database tables
def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS locker (
            id INTEGER PRIMARY KEY,
            status TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT,
            event_time TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            name TEXT PRIMARY KEY,
            value TEXT
        )
    """)

    conn.execute("""
        INSERT OR IGNORE INTO locker (id, status)
        VALUES (1, 'LOCKED')
    """)

    conn.execute("""
        INSERT OR IGNORE INTO settings (name, value)
        VALUES ('security_alert', 'No Security Alert')
    """)

    conn.commit()
    conn.close()


# Save activity history
def add_event(message):
    conn = get_db()

    conn.execute(
        "INSERT INTO events (message, event_time) VALUES (?, ?)",
        (message, datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
    )

    conn.commit()
    conn.close()


# Get locker status
def get_status():
    conn = get_db()

    result = conn.execute(
        "SELECT status FROM locker WHERE id = 1"
    ).fetchone()

    conn.close()
    return result["status"]


# Update locker status
def update_status(status):
    conn = get_db()

    conn.execute(
        "UPDATE locker SET status = ? WHERE id = 1",
        (status,)
    )

    conn.commit()
    conn.close()


# Get security alert
def get_alert():
    conn = get_db()

    result = conn.execute(
        "SELECT value FROM settings WHERE name = 'security_alert'"
    ).fetchone()

    conn.close()
    return result["value"]


# Update security alert
def update_alert(value):
    conn = get_db()

    conn.execute(
        "UPDATE settings SET value = ? WHERE name = 'security_alert'",
        (value,)
    )

    conn.commit()
    conn.close()


# Admin login
@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:

            session["admin"] = username
            add_event("Admin logged in")

            return redirect(url_for("dashboard"))

        flash("Invalid username or password", "error")

    if session.get("admin"):
        return redirect(url_for("dashboard"))

    return render_template("index.html", page="login")


# Admin dashboard
@app.route("/dashboard")
def dashboard():

    if not session.get("admin"):
        return redirect(url_for("home"))

    conn = get_db()

    events = conn.execute("""
        SELECT message, event_time
        FROM events
        ORDER BY id DESC
    """).fetchall()

    total_events = conn.execute(
        "SELECT COUNT(*) AS total FROM events"
    ).fetchone()["total"]

    conn.close()

    return render_template(
        "index.html",
        page="dashboard",
        locker_status=get_status(),
        security_alert=get_alert(),
        events=events,
        total_events=total_events
    )


# Lock locker
@app.route("/lock", methods=["POST"])
def lock():

    if not session.get("admin"):
        return redirect(url_for("home"))

    update_status("LOCKED")
    add_event("Locker locked")

    flash("Locker locked successfully", "success")
    return redirect(url_for("dashboard"))


# Unlock locker
@app.route("/unlock", methods=["POST"])
def unlock():

    if not session.get("admin"):
        return redirect(url_for("home"))

    update_status("UNLOCKED")
    add_event("Locker unlocked")

    flash("Locker unlocked successfully", "success")
    return redirect(url_for("dashboard"))


# Generate security alert
@app.route("/alert", methods=["POST"])
def alert():

    if not session.get("admin"):
        return redirect(url_for("home"))

    update_alert("SECURITY ALERT DETECTED!")
    add_event("Security alert generated")

    flash("Security alert generated", "success")
    return redirect(url_for("dashboard"))


# Reset security alert
@app.route("/reset-alert", methods=["POST"])
def reset_alert():

    if not session.get("admin"):
        return redirect(url_for("home"))

    update_alert("No Security Alert")
    add_event("Security alert reset")

    flash("Security alert reset", "success")
    return redirect(url_for("dashboard"))


# Admin logout
@app.route("/logout")
def logout():

    if session.get("admin"):
        add_event("Admin logged out")

    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":

    init_db()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
