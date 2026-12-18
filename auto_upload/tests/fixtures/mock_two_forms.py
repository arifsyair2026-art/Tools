# tests/fixtures/mock_two_forms.py
"""P8-4: dua form upload, yang PERTAMA selalu menolak, yang KEDUA menerima.

Sebelum #8 tool berhenti di form pertama (gallery.php) -> NO-GO, padahal
team.php terbuka dan .php dieksekusi di sana.
"""
from flask import Flask, request, redirect, session
import os

app = Flask(__name__)
app.secret_key = "two_forms"
GALLERY_DIR = "mock_two_forms_gallery"
TEAM_DIR = "mock_two_forms_team"
for d in (GALLERY_DIR, TEAM_DIR):
    os.makedirs(d, exist_ok=True)

FORM_HTML = (
    '<h1>{title}</h1><a href="/logout">Logout</a>'
    '<form method="POST" enctype="multipart/form-data" action="{action}">'
    '<input type="file" name="image"><button>Upload</button></form>{links}'
)


def _links(d):
    try:
        files = sorted(os.listdir(d))
    except OSError:
        files = []
    return "".join(f'<a href="/uploads/{f}">{f}</a> ' for f in files)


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
    return ('<h1>Dashboard</h1><a href="/logout">Logout</a>'
            '<a href="/admin/gallery.php">Gallery</a> <a href="/admin/team.php">Team</a>')


@app.route("/logout")
def logout():
    session.pop("user", None)
    return "out"


@app.route("/admin/gallery.php", methods=["GET", "POST"])
def gallery():
    if "user" not in session:
        return redirect("/login")
    if request.method == "POST":
        # form yang selalu menolak: tidak menulis apa pun, balas 302
        return redirect("/admin/gallery.php")
    return FORM_HTML.format(title="Gallery", action="/admin/gallery.php", links=_links(GALLERY_DIR))


@app.route("/admin/team.php", methods=["GET", "POST"])
def team():
    if "user" not in session:
        return redirect("/login")
    if request.method == "POST":
        f = request.files.get("image")
        if f:
            os.makedirs(TEAM_DIR, exist_ok=True)
            f.save(os.path.join(TEAM_DIR, f.filename))
        return redirect("/admin/team.php")
    return FORM_HTML.format(title="Team", action="/admin/team.php", links=_links(TEAM_DIR))


@app.route("/uploads/<filename>")
def serve(filename):
    for d in (TEAM_DIR, GALLERY_DIR):
        path = os.path.join(d, filename)
        if os.path.exists(path):
            with open(path, "rb") as fh:
                content = fh.read()
            if filename.endswith(".php"):
                text = content.decode("utf-8", errors="ignore")
                if "7*191" in text:
                    return "1337", 200, {"Content-Type": "text/html"}
                return text, 200, {"Content-Type": "text/plain"}
            return content, 200, {"Content-Type": "application/octet-stream"}
    return "404", 404
