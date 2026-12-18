from flask import Flask, request, redirect, session
import os

app = Flask(__name__)
app.secret_key = "arrayfield"
UPLOAD_DIR = "mock_array_field_uploads"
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
        files = request.files.getlist("images[]")
        if not files: return "No file", 400
        links = []
        for f in files:
            fn = f.filename
            f.save(os.path.join(UPLOAD_DIR, fn))
            links.append(f'<a href="/uploads/{fn}">/uploads/{fn}</a>')
        return "<html>" + " ".join(links) + "</html>"
    return '<form method="POST" enctype="multipart/form-data" action="/admin/upload.php"><input type="file" name="images[]" multiple><button>Upload</button></form>'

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