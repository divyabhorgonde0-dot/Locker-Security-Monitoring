
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

locker_status = "Locked"
security_alert = "No Security Alert"

@app.route("/")
def home():
    return render_template("index.html",
                           locker_status=locker_status,
                           security_alert=security_alert)

@app.route("/lock", methods=["POST"])
def lock():
    global locker_status
    locker_status = "Locked"
    return redirect(url_for("home"))

@app.route("/unlock", methods=["POST"])
def unlock():
    global locker_status
    locker_status = "Unlocked"
    return redirect(url_for("home"))

@app.route("/alert", methods=["POST"])
def alert():
    global security_alert
    security_alert = "Warning! Suspicious activity detected."
    return redirect(url_for("home"))

@app.route("/reset-alert", methods=["POST"])
def reset_alert():
    global security_alert
    security_alert = "No Security Alert"
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
