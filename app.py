
from flask import Flask, render_template, request, redirect, url_for, session
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = "smart_locker_secret_key_2026"

# Admin login details
USERNAME = "admin"
PASSWORD = "locker123"

# Locker information
locker_status = "Unlocked"
security_alert = "No Security Alert"
activity_history = []


# Record activities
def add_activity(message):
    activity_history.insert(0, {
        "message": message,
        "time": datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")
    })


# Login protection
def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "admin" not in session:
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


# Login page
@app.route("/", methods=["GET", "POST"])
def login():
    error = ""

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if username == USERNAME and password == PASSWORD:
            session["admin"] = username
            add_activity("Admin logged in")
            return redirect(url_for("dashboard"))

        error = "Invalid username or password!"

    return render_template(
        "index.html",
        page="login",
        error=error
    )


# Admin dashboard
@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():

    if request.method == "POST":
        return redirect(url_for("dashboard"))

    return render_template(
        "index.html",
        page="dashboard",
        locker_status=locker_status,
        security_alert=security_alert,
        history=activity_history
    )


# Lock locker
@app.route("/lock", methods=["GET", "POST"])
@login_required
def lock():
    global locker_status
    if request.method == "POST":
        locker_status = "Locked"
        add_activity("Locker Locked")
    return redirect(url_for("dashboard"))


# Unlock locker
@app.route("/unlock", methods=["GET", "POST"])
@login_required
def unlock():
    global locker_status
    if request.method == "POST":
        locker_status = "Unlocked"
        add_activity("Locker Unlocked")
    return redirect(url_for("dashboard"))


# Generate security alert
@app.route("/generate_alert", methods=["GET", "POST"])
@login_required
def generate_alert():
    global security_alert
    if request.method == "POST":
        security_alert = "WARNING: Suspicious Activity Detected!"
        add_activity("Security Alert Generated")
    return redirect(url_for("dashboard"))


# Reset security alert
@app.route("/reset_alert", methods=["GET", "POST"])
@login_required
def reset_alert():
    global security_alert
    if request.method == "POST":
        security_alert = "No Security Alert"
        add_activity("Security Alert Reset")
    return redirect(url_for("dashboard"))


# Logout
@app.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    if request.method == "POST":
        add_activity("Admin logged out")
        session.clear()
    return redirect(url_for("login"))


# Run application
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
