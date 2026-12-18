# tests/fixtures/mock_persist.py
from flask import Flask, request, redirect, session
import os, re

app = Flask(__name__)
app.secret_key = "persist_test"

UPLOAD_DIR = "mock_persist_uploads"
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
        f.save(os.path.join(UPLOAD_DIR, fn))
        return f'<html>Saved: <a href="/uploads/{fn}">/uploads/{fn}</a></html>'
    return '<form method="POST" enctype="multipart/form-data"><input type="file" name="file"><button>Upload</button></form>'


@app.route("/uploads/<filename>")
def serve(filename):
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path): return "404", 404
    with open(path, "rb") as f:
        content = f.read()

    if filename.endswith(".php") or filename.endswith(".phtml"):
        text = content.decode("utf-8", errors="ignore")

        if "7*191" in text:
            return "1337", 200, {"Content-Type": "text/html"}

        key_match = re.search(r"hash_equals\('([^']+)'", text)
        if key_match:
            expected_key = key_match.group(1)
            provided_key = request.args.get("k", "")
            if provided_key == expected_key:
                return "PERSIST-Linux-tester", 200, {"Content-Type": "text/html"}
            return "", 200, {"Content-Type": "text/html"}

        if "echo" in text:
            return "FILE-KUSTOM-DIEKSEKUSI", 200, {"Content-Type": "text/html"}

        return "PHP executed but empty", 200, {"Content-Type": "text/html"}

    return content, 200, {"Content-Type": "application/octet-stream"}