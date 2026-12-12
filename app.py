
from flask import Flask, render_template, request, redirect, url_for, session
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = "locker_project_secret_key_change_later"

# Demo login details
USERNAME = "admin"
PASSWORD = "locker123"

# Locker information
locker_status = "Unlocked"
security_alert = "No Security Alert"
activity_history = []


def add_activity(message):
    activity_history.insert(0, {
        "message": message,
        "time": datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")
    })


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "admin" not in session:
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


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
        else:
            error = "Invalid username or password!"

    return render_template("index.html", page="login", error=error)


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template(
        "index.html",
        page="dashboard",
        locker_status=locker_status,
        security_alert=security_alert,
        history=activity_history
    )


@app.route("/lock", methods=["POST"])
@login_required
def lock():
    global locker_status
    locker_status = "Locked"
    add_activity("Locker Locked")
    return redirect(url_for("dashboard"))


@app.route("/unlock", methods=["POST"])
@login_required
def unlock():
    global locker_status
    locker_status = "Unlocked"
    add_activity("Locker Unlocked")
    return redirect(url_for("dashboard"))


@app.route("/generate_alert", methods=["POST"])
@login_required
def generate_alert():
    global security_alert
    security_alert = "WARNING: Suspicious Activity Detected!"
    add_activity("Security Alert Generated")
    return redirect(url_for("dashboard"))


@app.route("/reset_alert", methods=["POST"])
@login_required
def reset_alert():
    global security_alert
    security_alert = "No Security Alert"
    add_activity("Security Alert Reset")
    return redirect(url_for("dashboard"))


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    add_activity("Admin logged out")
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
