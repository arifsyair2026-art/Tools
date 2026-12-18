# tests/fixtures/mock_hard.py
from flask import Flask, request, redirect, session, Response
import os
import re
import random

app = Flask(__name__)
app.secret_key = "hard_test"

UPLOAD_DIR = os.path.join(os.getcwd(), "mock_uploads_hard")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session['user'] = 'admin'
        return redirect("/dashboard")
    return '<form method="POST">User: <input name="u"><br>Pass: <input type="password" name="p"><button>Login</button></form>'

@app.route("/dashboard")
def dashboard():
    if 'user' not in session: return redirect("/login")
    # Sengaja pakai kata "logout" biar tool yakin ini beneran dashboard
    return '<h1>Dashboard</h1><a href="/logout">Logout</a><br><a href="/admin/upload.php">Upload File</a>'

@app.route("/admin/upload.php", methods=["GET", "POST"])
def upload():
    if 'user' not in session: return redirect("/login")
    
    if request.method == "POST":
        file = request.files.get("file")
        if file:
            # SERVER JAHAT: Nge-rename file jadi angka random!
            ext = os.path.splitext(file.filename)[1]
            new_name = f"172819_{random.randint(100,999)}{ext}"
            filepath = os.path.join(UPLOAD_DIR, new_name)
            file.save(filepath)
            
            # Balikin URL yang udah di-rename
            return f'<html>Sukses! File disimpan sebagai <a href="/uploads/{new_name}">/uploads/{new_name}</a></html>'
        return "No file", 400

    return '<form method="POST" enctype="multipart/form-data"><input type="file" name="file"><button>Upload</button></form>'

@app.route("/uploads/<filename>")
def serve(filename):
    filepath = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(filepath): return "404", 404
    
    # Baca isi file asli
    with open(filepath, "rb") as f:
        actual_content = f.read()
        
    # Simulasi eksekusi PHP
    if filename.endswith(".php"):
        content_str = actual_content.decode('utf-8', errors='ignore')
        m = re.search(r"P-[a-z0-9]{6}-", content_str)
        if m:
            return f"{m.group(0)}1337-Linux-www-data", 200, {"Content-Type": "text/html"}
        if "7*191" in content_str:
            return "1337", 200, {"Content-Type": "text/html"}
        if "echo" in content_str:
            return "FILE-KUSTOM-DIEKSEKUSI", 200, {"Content-Type": "text/html"}
            
    # Kembalikan isi byte asli untuk .txt atau file kontrol
    return actual_content, 200, {"Content-Type": "text/plain"}

if __name__ == "__main__":
    app.run(port=8085)