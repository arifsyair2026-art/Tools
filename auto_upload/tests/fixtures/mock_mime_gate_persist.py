

from flask import Flask, request, redirect, session
import os
import re
import uuid

app = Flask(__name__)
app.secret_key = "mime_gate_persist"
UPLOAD_DIR = "mock_mime_gate_persist_uploads"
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


@app.route("/admin/upload.php", methods=["GET"])
def upload_page():
    if "user" not in session:
        return redirect("/login")
    files = sorted(os.listdir(UPLOAD_DIR)) if os.path.exists(UPLOAD_DIR) else []
    links = "".join(f'<a href="/uploads/gallery/{f}">{f}</a> ' for f in files)
    return (
        '<h1>Upload</h1><a href="/logout">Logout</a>'
        '<form method="POST" enctype="multipart/form-data" action="/admin/upload.php">'
        '<input type="file" name="file"><button>Upload</button></form>'
        f"<div>{links}</div>"
    )


@app.route("/admin/upload.php", methods=["POST"])
def upload_post():
    if "user" not in session:
        return redirect("/login")
    f = request.files.get("file")
    if not f:
        return redirect("/admin/upload.php")
    if not f.content_type or not f.content_type.startswith("image/"):
        return redirect("/admin/upload.php")      # MIME gate, 302 tanpa URL
    ext = os.path.splitext(f.filename)[1] or ".jpg"
    new_name = f"{uuid.uuid4().hex[:13]}{ext}"
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    f.save(os.path.join(UPLOAD_DIR, new_name))
    return redirect("/admin/upload.php")          # rename + 302 tanpa URL


@app.route("/uploads/gallery/<filename>")
def serve(filename):
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path):
        return "404", 404
    with open(path, "rb") as fh:
        content = fh.read()

    if filename.endswith(".php") or filename.endswith(".php5"):
        text = content.decode("utf-8", errors="ignore")
        if "7*191" in text:
            return "1337", 200, {"Content-Type": "text/html"}
        key_match = re.search(r"hash_equals\('([^']+)'", text)
        if key_match:                             # emulasi loader PHP
            if request.args.get("k", "") == key_match.group(1):
                return "PERSIST-Linux-tester", 200, {"Content-Type": "text/html"}
            return "", 200, {"Content-Type": "text/html"}
        if "echo" in text:
            return "FILE-KUSTOM-DIEKSEKUSI", 200, {"Content-Type": "text/html"}
        return "PHP executed but empty", 200, {"Content-Type": "text/html"}

    if filename.endswith(".phtml") or filename.endswith(".phar"):
        return content, 200, {"Content-Type": "text/plain"}
    return content, 200, {"Content-Type": "application/octet-stream"}
