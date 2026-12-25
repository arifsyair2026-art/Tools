# tests/fixtures/mock_whitelist_only.py
# Fixture P10-6: form writable untuk .jpg tetapi .php/.a1b2 ditolak whitelist.
# Dipakai untuk membuktikan kontrol .jpg membedakan "form mati" dari
# "writable tapi ekstensi dibatasi".
import os
from flask import Flask, request, redirect, session, send_from_directory

app = Flask(__name__)
app.secret_key = "whitelist_only"
UPLOAD_DIR = os.path.join(os.getcwd(), "mock_whitelist_uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED = (".jpg", ".jpeg", ".png", ".gif")
STORE = {"jpg_ok": 0, "other_rejected": 0}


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
        if f and f.filename.lower().endswith(ALLOWED):
            f.save(os.path.join(UPLOAD_DIR, f.filename))
            STORE["jpg_ok"] += 1
            return f'Saved: /uploads/{f.filename}'
        STORE["other_rejected"] += 1
        return "Invalid image format.", 200
    return (
        '<form method="POST" enctype="multipart/form-data" action="/admin/upload.php">'
        '<input type="file" name="file">'
        '<button type="submit" name="save" value="submit">Upload</button>'
        '</form>'
    )


@app.route("/uploads/<path:filename>")
def serve(filename):
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path):
        return "404 Not Found", 404
    return send_from_directory(UPLOAD_DIR, filename)
