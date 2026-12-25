# tests/fixtures/mock_login_action.py
from flask import Flask, request, redirect, session

app = Flask(__name__)
app.secret_key = "login_action"


@app.route("/admin", methods=["GET"])
def login_page():
    return (
        '<form method="POST" action="/Login?Ac=Admin">'
        '<input name="u"><input type="password" name="p">'
        '<button>Login</button></form>'
    )


@app.route("/Login", methods=["POST"])
def login_post():
    if request.form.get("u") == "admin" and request.form.get("p") == "password":
        session["user"] = "admin"
        return redirect("/dashboard")
    return "bad", 401


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/admin")
    return '<h1>Dashboard</h1><a href="/logout">Logout</a>'


@app.route("/logout")
def logout():
    session.pop("user", None)
    return "out"