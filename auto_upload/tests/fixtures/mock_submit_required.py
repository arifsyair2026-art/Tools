# tests/fixtures/mock_submit_required.py
# Fixture P10-1: handler upload hanya memproses kalau tombol submit (save)
# ikut terkirim. Meniru panel PHP nyata: if (!isset($_POST['save'])) return;
import os
from flask import Flask, request, redirect, session, send_from_directory

app = Flask(__name__)
app.secret_key = "submit_required"
UPLOAD_DIR = os.path.join(os.getcwd(), "mock_submit_uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

HITS = {"no_save": 0, "with_save": 0}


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
        if not request.form.get("save"):
            HITS["no_save"] += 1
            # handler tidak jalan: balas halaman form lagi (200)
            return form_html(), 200
        HITS["with_save"] += 1
        f = request.files.get("file")
        if not f or not f.filename:
            return form_html(), 200
        f.save(os.path.join(UPLOAD_DIR, f.filename))
        return redirect("/admin/upload.php?ok=1")
    return form_html()


def form_html():
    return (
        '<form method="POST" enctype="multipart/form-data" action="/admin/upload.php">'
        '<input type="hidden" name="_csrf" value="tok123">'
        '<input type="file" name="file">'
        '<button type="submit" name="save" value="submit">Upload File</button>'
        '</form>'
    )


@app.route("/uploads/<path:filename>")
def serve(filename):
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path):
        return "404 Not Found", 404
    if filename.lower().endswith((".php", ".phtml")):
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
        if "7*191" in text:
            return "1337", 200, {"Content-Type": "text/html"}
        return "exec", 200, {"Content-Type": "text/html"}
    return send_from_directory(UPLOAD_DIR, filename)
