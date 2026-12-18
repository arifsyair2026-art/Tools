from flask import Flask, request, redirect, session
import os

app = Flask(__name__)
app.secret_key = "drillup"
UPLOAD_DIR = "mock_drill_up_uploads"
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
    return '<h1>Dashboard</h1><a href="/logout">Logout</a><a href="/admin/up.php">Upload</a>'

@app.route("/logout")
def logout():
    session.pop("user", None)
    return "out"

@app.route("/admin/up.php", methods=["GET", "POST"])
def up():
    if "user" not in session: return redirect("/login")
    if request.method == "POST":
        f = request.files.get("file")
        if not f: return "No file", 400
        fn = f.filename
        f.save(os.path.join(UPLOAD_DIR, fn))
        return f'<html>Saved: <a href="/uploads/{fn}">/uploads/{fn}</a></html>'
    return '<form method="POST" enctype="multipart/form-data" action="/admin/up.php"><input type="hidden" name="token" value="xyz"><input type="file" name="file"><button>Upload</button></form>'

@app.route("/uploads/<filename>")
def serve(filename):
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path): return "404", 404
    with open(path, "rb") as f:
        content = f.read()
    if filename.endswith(".php"):
        text = content.decode("utf-8", errors="ignore")
        if "7*191" in text: return "1337", 200, {"Content-Type": "text/html"}
    return content, 200, {"Content-Type": "application/octet-stream"}