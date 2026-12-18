# tests/fixtures/mock_403_brute.py
from flask import Flask, request, redirect, session, Response
app = Flask(__name__)
app.secret_key = "test403"

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("username") == "admin" and request.form.get("password") == "password":
            session["user"] = "admin"
            return redirect("/dashboard")
        return "Login failed", 401
    return '<form method="POST"><input name="username"><input type="password" name="password"><button>Login</button></form>'

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")
    return '<h1>Dashboard</h1><a href="/logout">Logout</a>'

@app.route("/logout")
def logout():
    session.pop("user", None)
    return "logged out"

@app.route("/admin/upload.php")
def blocked1():
    return Response("Forbidden", status=403)

@app.route("/admin/uploader.php")
def blocked2():
    return Response("Forbidden", status=403)

@app.route("/admin/upload_file.php")
def blocked3():
    return Response("Forbidden", status=403)