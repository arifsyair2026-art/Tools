# tests/fixtures/mock_orphan_handler.py
"""P8-2 B3: form yang terlihat hanya menerima gambar, sementara handler yatim
/admin/uploadify.php (tidak ditautkan, tidak ada di panel_paths.txt) menerima
ekstensi apa pun dan mengeksekusi .php.
"""
from flask import Flask, request, redirect, session
import os

app = Flask(__name__)
app.secret_key = "orphan"
UPLOAD_DIR = "mock_orphan_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXT = (".jpg", ".jpeg", ".png", ".gif")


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
    return '<h1>Dashboard</h1><a href="/logout">Logout</a><a href="/admin/gallery.php">Gallery</a>'


@app.route("/logout")
def logout():
    session.pop("user", None)
    return "out"


@app.route("/admin/gallery.php", methods=["GET", "POST"])
def gallery():
    """Handler resmi: hanya gambar. .php tidak pernah ditulis."""
    if "user" not in session:
        return redirect("/login")
    if request.method == "POST":
        f = request.files.get("image")
        if f and f.filename.lower().endswith(ALLOWED_EXT):
            os.makedirs(UPLOAD_DIR, exist_ok=True)
            f.save(os.path.join(UPLOAD_DIR, f.filename))
        return redirect("/admin/gallery.php")
    try:
        files = sorted(os.listdir(UPLOAD_DIR))
    except OSError:
        files = []
    links = "".join(f'<a href="/uploads/{x}">{x}</a> ' for x in files)
    return ('<h1>Gallery</h1><a href="/logout">Logout</a>'
            '<form method="POST" enctype="multipart/form-data" action="/admin/gallery.php">'
            '<input type="file" name="image"><button>Upload</button></form>'
            f"<div>{links}</div>")


@app.route("/admin/uploadify.php", methods=["GET", "POST"])
def orphan_uploader():
    """Handler yatim: tidak terhubung ke UI mana pun, terima semua ekstensi."""
    if request.method == "POST":
        f = request.files.get("file") or request.files.get("upload")
        if f:
            os.makedirs(UPLOAD_DIR, exist_ok=True)
            f.save(os.path.join(UPLOAD_DIR, f.filename))
            return f'{{"uploads":[{{"name":"{f.filename}","url":"/uploads/{f.filename}"}}]}}', 200
    return ('<html><body><h3>Uploader</h3>'
            '<form method="POST" enctype="multipart/form-data">'
            '<input type="file" name="file"><button>Go</button></form></body></html>')


@app.route("/uploads/<filename>")
def serve(filename):
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path):
        return "404", 404
    with open(path, "rb") as fh:
        content = fh.read()
    if filename.endswith(".php"):
        text = content.decode("utf-8", errors="ignore")
        if "7*191" in text:
            return "1337", 200, {"Content-Type": "text/html"}
        return text, 200, {"Content-Type": "text/plain"}
    return content, 200, {"Content-Type": "application/octet-stream"}
