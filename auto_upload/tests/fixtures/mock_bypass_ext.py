# tests/fixtures/mock_bypass_ext.py
"""P8-2 B1: server TIDAK mengeksekusi .php (disajikan sebagai source) tetapi
mengeksekusi <nama>.php.jpg (AddHandler di hulu). Sebelum #8 hasilnya
UPLOAD_OK_NO_EXEC lalu berhenti; dengan ladder double-ext harus RCE.
"""
from flask import Flask, request, redirect, session
import os

app = Flask(__name__)
app.secret_key = "bypass_ext"
UPLOAD_DIR = "mock_bypass_ext_uploads"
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
        f = request.files.get("image")
        if f:
            os.makedirs(UPLOAD_DIR, exist_ok=True)
            f.save(os.path.join(UPLOAD_DIR, f.filename))
        return redirect("/admin/upload.php")
    try:
        files = sorted(os.listdir(UPLOAD_DIR))
    except OSError:
        files = []
    links = "".join(f'<a href="/uploads/{x}">{x}</a> ' for x in files)
    return ('<h1>Upload</h1><a href="/logout">Logout</a>'
            '<form method="POST" enctype="multipart/form-data" action="/admin/upload.php">'
            '<input type="file" name="image"><button>Upload</button></form>'
            f"<div>{links}</div>")


@app.route("/uploads/<filename>")
def serve(filename):
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path):
        return "404", 404
    with open(path, "rb") as fh:
        content = fh.read()
    text = content.decode("utf-8", errors="ignore")
    # AddHandler di hulu: HANYA *.php.jpg yang di-route ke interpreter
    if filename.endswith(".php.jpg"):
        if "7*191" in text:
            return "1337", 200, {"Content-Type": "text/html"}
        return "executed", 200, {"Content-Type": "text/html"}
    # .php justru disajikan mentah (source leak)
    if filename.endswith(".php"):
        return text, 200, {"Content-Type": "text/plain"}
    return content, 200, {"Content-Type": "application/octet-stream"}
