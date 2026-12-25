# tests/fixtures/mock_wall.py
from flask import Flask, Response

app = Flask(__name__)

WALL_HTML = """<!DOCTYPE html><html><head><title>One moment, please...</title></head>
<body>
<script nonce="abc">setTimeout(function(){location.reload();}, 5000);</script>
<div>wssplashchk</div>
<a href="/admin">/admin</a> <a href="/kcfinder/browse.php">/kcfinder/browse.php</a>
</body></html>"""


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>", methods=["GET", "POST"])
def everything(path):
    return Response(WALL_HTML, status=200, content_type="text/html")