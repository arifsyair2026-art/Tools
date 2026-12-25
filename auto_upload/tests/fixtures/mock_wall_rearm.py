# tests/fixtures/mock_wall_rearm.py
from flask import Flask, request, redirect, session

app = Flask(__name__)
app.secret_key = "wall_rearm"
STATE = {"hits": 0}

WALL = (
    "<html><head><title>One moment, please...</title></head>"
    "<body>wssplashchk<script>setTimeout(function(){location.reload();}, 5000);"
    "</script></body></html>"
)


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
    STATE["hits"] += 1
    if STATE["hits"] >= 2:
        return WALL, 200, {"Content-Type": "text/html"}
    return (
        '<h1>Dashboard</h1><a href="/logout">Logout</a>'
        '<a href="/admin/upload.php">Upload</a>'
    )


@app.route("/logout")
def logout():
    session.pop("user", None)
    return "out"