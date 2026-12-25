# tests/fixtures/mock_rename_upload.py
# Fixture P10-7: handler menerima .jpg, MENAMAI ULANG file (slug+timestamp),
# lalu redirect dengan Msg=Added. locate_stored_file tidak bisa melacak
# nama barunya -> tool harus bilang "form AKTIF tapi file di-rename",
# bukan "form tidak writable".
import os
import time
from flask import Flask, request, redirect, session

app = Flask(__name__)
app.secret_key = "rename_upload"
UPLOAD_DIR = os.path.join(os.getcwd(), "mock_rename_uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

STATE = {"stored": []}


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
    return '<h1>Dashboard</h1><a href="/logout">Logout</a><a href="/admin/add-item.php">Add</a>'


@app.route("/logout")
def logout():
    session.pop("user", None)
    return "out"


@app.route("/admin/add-item.php", methods=["GET", "POST"])
def add_item():
    if "user" not in session:
        return redirect("/login")
    if request.method == "POST":
        f = request.files.get("file")
        if not f or not f.filename.lower().endswith((".jpg", ".jpeg", ".png")):
            return "Invalid image format.", 200
        newname = f"item-{int(time.time())}.jpg"
        f.save(os.path.join(UPLOAD_DIR, newname))
        STATE["stored"].append(newname)
        return redirect("/admin/add-item.php?Ac=1&Msg=Data+Added+Successfully")
    return (
        '<form method="POST" enctype="multipart/form-data" action="/admin/add-item.php">'
        '<input type="file" name="file">'
        '<button type="submit" name="save" value="submit">Upload</button></form>'
    )
