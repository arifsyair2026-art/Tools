# tests/fixtures/mock_wall_browser.py
from flask import Flask, request, make_response

app = Flask(__name__)

WALL = (
    "<html><head><title>One moment, please...</title></head>"
    "<body>wssplashchk<script>setTimeout(function(){location.reload();}, 5000);"
    "</script></body></html>"
)

DASH = (
    '<h1>Dashboard</h1><a href="/logout">Logout</a>'
    '<a href="/admin/upload.php">Upload</a>'
)


@app.route("/", defaults={"path": ""}, methods=["GET", "POST"])
@app.route("/<path:path>", methods=["GET", "POST"])
def catch_all(path):
    if path == "login":
        return WALL, 200, {"Content-Type": "text/html"}

    if request.cookies.get("auth") == "1":
        if path == "dashboard":
            return DASH, 200, {"Content-Type": "text/html"}
        return "404", 404

    return WALL, 200, {"Content-Type": "text/html"}