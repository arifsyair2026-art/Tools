# tests/fixtures/mock_hard.py
from flask import Flask, request, redirect, session, Response
import os
import time

app = Flask(__name__)
app.secret_key = "hard_test"

@app.route("/mock/rename/upload", methods=["POST"])
def rename_upload():
    file = request.files.get("file")
    if file:
        # Server jahat: Rename file jadi timestamp
        ext = os.path.splitext(file.filename)[1]
        new_name = f"1797192148_202{ext}"
        return f"<html>Sukses! File disimpan sebagai /uploads/{new_name}</html>"
    return "No file", 400

@app.route("/mock/login_fail", methods=["GET", "POST"])
def login_fail():
    if request.method == "POST":
        # Server jahat: Set cookie, tapi tetap tampilkan form login dan kata "Menu Admin"
        session['user'] = 'admin'
        return """
        <html><body>
        <h1>Menu Admin Error</h1>
        <form method="POST"><input type="password" name="pass"></form>
        </body></html>
        """
    return '<form method="POST"><input type="password" name="pass"></form>'

@app.route("/mock/rate_limit", methods=["POST"])
def rate_limit():
    # Server jahat: Selalu balas 429
    return "Too Many Requests", 429, {"Retry-After": "2"}

if __name__ == "__main__":
    app.run(port=8085)