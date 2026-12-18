from flask import Flask, request, redirect, session
import os

app = Flask(__name__)
app.secret_key = "outofform"
UPLOAD_DIR = "mock_out_of_form_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session["user"] = "admin"
        return redirect("/dashboard")
    return '<form method="POST"><input name="u"><input type="password" name="p"><button>Login</button></form>'

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session: return redirect("/login")
    if request.method == "POST":
        f = request.files.get("file")
        if not f: return "No file", 400
        fn = f.filename
        f.save(os.path.join(UPLOAD_DIR, fn))
        return f'<html>Saved: <a href="/uploads/{fn}">/uploads/{fn}</a></html>'
    return '<h1>Dashboard</h1><a href="/logout">Logout</a><div><input type="hidden" name="token" value="abc"><input type="file" name="file"></div>'

@app.route("/logout")
def logout():
    session.pop("user", None)
    return "out"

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