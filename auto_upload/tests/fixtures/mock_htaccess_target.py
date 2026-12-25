# tests/fixtures/mock_htaccess_target.py
from flask import Flask, request, redirect, session
import os

app = Flask(__name__)
app.secret_key = "htaccess_target"
UPLOAD_DIR = "mock_htaccess_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

STATE = {"htaccess_active": False}


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session["user"] = "admin"
        return redirect("/dashboard")
    return (
        '<form method="POST"><input name="u">'
        '<input type="password" name="p"><button>Login</button></form>'
    )


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")
    return (
        '<h1>Dashboard</h1><a href="/logout">Logout</a>'
        '<a href="/admin/upload.php">Upload</a>'
    )


@app.route("/logout")
def logout():
    session.pop("user", None)
    return "out"


@app.route("/admin/upload.php", methods=["GET", "POST"])
def upload():
    if "user" not in session:
        return redirect("/login")
    if request.method == "POST":
        f = request.files.get("file")
        if f:
            if f.filename == ".htaccess":
                STATE["htaccess_active"] = True
                return redirect("/admin/upload.php")
            if not f.filename.lower().endswith((".jpg", ".jpeg", ".png")):
                return redirect("/admin/upload.php")
            f.save(os.path.join(UPLOAD_DIR, f.filename))
        return redirect("/admin/upload.php")
    return (
        '<form method="POST" enctype="multipart/form-data" action="/admin/upload.php">'
        '<input type="file" name="file"><button>Upload</button></form>'
    )


@app.route("/uploads/<filename>")
def serve(filename):
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path):
        return "404", 404
    with open(path, "rb") as fh:
        content = fh.read()
    text = content.decode("utf-8", errors="ignore")
    if STATE["htaccess_active"] and filename.lower().endswith((".jpg", ".jpeg", ".png")):
        if "7*191" in text:
            return "1337", 200, {"Content-Type": "text/html"}
    return content, 200, {"Content-Type": "application/octet-stream"}