
from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "smart_locker_demo_secret_2026"

# Demo admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "1234"

# Locker information
locker_status = "LOCKED"
security_alert = "No Security Alert"
events = []

def add_event(message):
    events.insert(0, {
        "message": message,
        "time": datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    })

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin"] = username
            add_event("Admin logged in")
            return redirect(url_for("dashboard"))

        flash("Invalid username or password")

    if session.get("admin"):
        return redirect(url_for("dashboard"))

    return render_template("index.html", page="login")


@app.route("/dashboard")
def dashboard():
    if not session.get("admin"):
        return redirect(url_for("home"))

    return render_template(
        "index.html",
        page="dashboard",
        locker_status=locker_status,
        security_alert=security_alert,
        events=events
    )


@app.route("/lock", methods=["POST"])
def lock():
    global locker_status

    if not session.get("admin"):
        return redirect(url_for("home"))

    locker_status = "LOCKED"
    add_event("Locker locked")
    flash("Locker locked successfully")
    return redirect(url_for("dashboard"))


@app.route("/unlock", methods=["POST"])
def unlock():
    global locker_status

    if not session.get("admin"):
        return redirect(url_for("home"))

    locker_status = "UNLOCKED"
    add_event("Locker unlocked")
    flash("Locker unlocked successfully")
    return redirect(url_for("dashboard"))


@app.route("/alert", methods=["POST"])
def alert():
    global security_alert

    if not session.get("admin"):
        return redirect(url_for("home"))

    security_alert = "SECURITY ALERT DETECTED!"
    add_event("Security alert generated")
    flash("Security alert generated")
    return redirect(url_for("dashboard"))


@app.route("/reset-alert", methods=["POST"])
def reset_alert():
    global security_alert

    if not session.get("admin"):
        return redirect(url_for("home"))

    security_alert = "No Security Alert"
    add_event("Security alert reset")
    flash("Security alert reset")
    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
