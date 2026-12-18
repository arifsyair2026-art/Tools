# tests/fixtures/mock_static_php.py
from flask import Flask, request, redirect, session
import os

app = Flask(__name__)
app.secret_key = "static_php"
UPLOAD_DIR = "mock_static_php_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session["user"] = "admin"
        return redirect("/dashboard")
    return '<form method="POST"><input name="u"><input type="password" name="p"><button>Login</button></form>'


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")
    return '<h1>Dashboard</h1><a href="/logout">Logout</a><a href="/admin/upload.php">Upload</a>'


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
        if not f:
            return "No file", 400
        fn = f.filename
        f.save(os.path.join(UPLOAD_DIR, fn))
        return f'<html>Saved: <a href="/uploads/{fn}">/uploads/{fn}</a></html>'
    return ('<form method="POST" enctype="multipart/form-data" action="/admin/upload.php">'
            '<input type="file" name="file"><button>Upload</button></form>')


@app.route("/uploads/<filename>")
def serve(filename):
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path):
        return "404", 404
    with open(path, "rb") as fh:
        content = fh.read()
    # .php TIDAK dieksekusi -> disajikan sebagai octet-stream mentah
    return content, 200, {"Content-Type": "application/octet-stream"}