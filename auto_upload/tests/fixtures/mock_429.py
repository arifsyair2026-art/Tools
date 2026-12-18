# tests/fixtures/mock_429.py
from flask import Flask, Response
app = Flask(__name__)

@app.route("/login", methods=["GET", "POST"])
def login():
    return Response("Too Many Requests", status=429, headers={"Retry-After": "1"})

@app.route("/admin/upload.php", methods=["GET", "POST"])
def upload():
    return Response("Too Many Requests", status=429, headers={"Retry-After": "1"})