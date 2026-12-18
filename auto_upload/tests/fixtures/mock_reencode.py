# tests/fixtures/mock_reencode.py
from flask import Flask, request, redirect, session
import os

app = Flask(__name__)
app.secret_key = "reencode_test"

UPLOAD_DIR = "mock_reencode_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session["user"] = "admin"
        return redirect("/dashboard")
    return '<form method="POST"><input name="u"><input type="password" name="p"><button>Login</button></form>'


@app.route("/dashboard")
def dashboard():
    if "user" not in session: return redirect("/login")
    return '<h1>Dashboard</h1><a href="/logout">Logout</a><a href="/admin/upload.php">Upload</a>'


@app.route("/logout")
def logout():
    session.pop("user", None)
    return "out"


@app.route("/admin/upload.php", methods=["GET", "POST"])
def upload():
    if "user" not in session: return redirect("/login")
    if request.method == "POST":
        f = request.files.get("file")
        if not f: return "No file", 400
        fn = f.filename
        data = f.read()
        # Simulasi GD re-encode: ubah isi
        modified = data + b"\x00REENCODED"
        with open(os.path.join(UPLOAD_DIR, fn), "wb") as w:
            w.write(modified)
        return f'<html>Saved: <a href="/uploads/{fn}">/uploads/{fn}</a></html>'
    return '<form method="POST" enctype="multipart/form-data"><input type="file" name="file"><button>Upload</button></form>'


@app.route("/uploads/<filename>")
def serve(filename):
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path): return "404", 404
    with open(path, "rb") as f:
        content = f.read()
    return content, 200, {"Content-Type": "application/octet-stream"}