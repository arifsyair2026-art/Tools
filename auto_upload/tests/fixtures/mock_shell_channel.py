# tests/fixtures/mock_shell_channel.py
"""P8-3: target yang punya RCE lewat .php, dan channel perintah harus dipakai
untuk MENULIS loader + engine (bukan lewat form).

Emulasi yang cukup untuk menguji protokol tool:
    ?k=KEY&w=1        -> cetak direktori file itu (__DIR__)
    ?k=KEY&h=<hex>    -> jalankan perintah: id / printf|base64 -d >|>> / md5sum
Loader (.php berisi hash_equals + include) menjawab "LOADER-RAN" hanya kalau
key benar, jadi verifikasi tool diuji apa adanya.
"""
from flask import Flask, request, redirect, session
import base64
import hashlib
import os
import re
import shlex

app = Flask(__name__)
app.secret_key = "shell_chan"
UPLOAD_DIR = "mock_shell_channel_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
DIR_ABS = os.path.abspath(UPLOAD_DIR)


def _safe_path(p):
    p = p.strip().strip("'\"")
    if not os.path.isabs(p):
        p = os.path.join(DIR_ABS, p)
    if os.path.abspath(p).startswith(DIR_ABS):
        return p
    return None


def _run_cmd(cmd):
    cmd = cmd.strip()
    if cmd in ("id", "whoami"):
        return "uid=1000(tester) gid=1000(tester)"
    m = re.match(r"^printf '%s' '([A-Za-z0-9+/=]*)' \| base64 -d (>>?) '?([^']+)'?$", cmd)
    if m:
        blob, op, path = m.group(1), m.group(2), m.group(3)
        target = _safe_path(path)
        if not target:
            return "permission denied"
        mode = "wb" if op == ">" else "ab"
        with open(target, mode) as fh:
            fh.write(base64.b64decode(blob))
        return ""
    m = re.match(r"^md5sum '?([^'|]+)'? \| cut -d' ' -f1$", cmd)
    if m:
        target = _safe_path(m.group(1))
        if target and os.path.exists(target):
            with open(target, "rb") as fh:
                return hashlib.md5(fh.read()).hexdigest()
        return ""
    return "sh: command not found"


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
    return '<h1>Dashboard</h1><a href="/logout">Logout</a><a href="/admin/gallery.php">Gallery</a>'


@app.route("/logout")
def logout():
    session.pop("user", None)
    return "out"


@app.route("/admin/gallery.php", methods=["GET", "POST"])
def gallery():
    if "user" not in session:
        return redirect("/login")
    if request.method == "POST":
        f = request.files.get("image")
        if f:
            os.makedirs(UPLOAD_DIR, exist_ok=True)
            f.save(os.path.join(UPLOAD_DIR, f.filename))
        return redirect("/admin/gallery.php")
    try:
        files = sorted(os.listdir(UPLOAD_DIR))
    except OSError:
        files = []
    links = "".join(f'<a href="/uploads/{x}">{x}</a> ' for x in files)
    return ('<h1>Gallery</h1><a href="/logout">Logout</a>'
            '<form method="POST" enctype="multipart/form-data" action="/admin/gallery.php">'
            '<input type="file" name="image"><button>Upload</button></form>'
            f"<div>{links}</div>")


@app.route("/uploads/<filename>")
def serve(filename):
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path):
        return "404", 404
    with open(path, "rb") as fh:
        raw = fh.read()
    text = raw.decode("utf-8", errors="ignore")

    if filename.endswith(".php"):
        if "7*191" in text:
            return "1337", 200, {"Content-Type": "text/html"}

        key_m = re.search(r"hash_equals\('([^']+)',\$k\)", text)
        if key_m and "filter_input" in text:          # channel perintah
            key = key_m.group(1)
            if request.args.get("k") != key:
                return "", 200, {"Content-Type": "text/html"}
            if request.args.get("w"):
                return DIR_ABS, 200, {"Content-Type": "text/html"}
            h = request.args.get("h", "")
            try:
                cmd = bytes.fromhex(h).decode("utf-8", errors="ignore")
            except ValueError:
                return "", 200, {"Content-Type": "text/html"}
            return _run_cmd(cmd), 200, {"Content-Type": "text/html"}

        load_m = re.search(r"hash_equals\('([^']+)',\$k\)", text)
        if load_m and "include $t" in text:           # loader
            if request.args.get("k") != load_m.group(1):
                return "", 200, {"Content-Type": "text/html"}
            eng = re.search(r"__DIR__\.'/([^']+)'", text)
            if not eng:
                return "", 200, {"Content-Type": "text/html"}
            epath = os.path.join(UPLOAD_DIR, eng.group(1))
            if not os.path.exists(epath):
                return "", 200, {"Content-Type": "text/html"}
            with open(epath, "rb") as fh:
                hexblob = fh.read()
            try:
                payload = bytes.fromhex(re.sub(rb"\s+", b"", hexblob).decode("ascii"))
            except (ValueError, UnicodeDecodeError):
                return "", 200, {"Content-Type": "text/html"}
            return f"LOADER-RAN:{len(payload)}B", 200, {"Content-Type": "text/html"}

        return text, 200, {"Content-Type": "text/plain"}

    return raw, 200, {"Content-Type": "application/octet-stream"}
