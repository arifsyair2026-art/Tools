# mock_server.py
import os
from flask import Flask, request, redirect, session, render_template_string, send_from_directory

app = Flask(__name__)
app.secret_key = "super_secret_mock_key"

UPLOAD_FOLDER = os.path.join(os.getcwd(), "mock_uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ─── TAHAP 1: RECON (phpinfo palsu) ──────────────────────────────────
@app.route("/phpinfo.php")
def phpinfo():
    return """
    <html><body>
    <h1>PHP Version 7.4.3</h1>
    <p>Server API: Apache 2.0 Handler (mod_php)</p>
    <p>disable_functions: <b>No value</b></p>
    <p>open_basedir: <b>No value</b></p>
    <p>upload_max_filesize: 2M</p>
    <p>_SERVER["USER"]: www-data</p>
    <p>DOCUMENT_ROOT: C:\\xampp\\htdocs</p>
    </body></html>
    """

# ─── TAHAP 2: LOGIN ──────────────────────────────────────────────────
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        print("\n=== [MOCK SERVER] MENERIMA DATA ===")
        print(request.form)  # <--- TAMBAHKAN BARIS INI
        print("===================================\n")

        # Simulasi login sederhana
        if request.form.get("username") == "admin" and request.form.get("password") == "password":
            session["user"] = "admin"
            return redirect("/dashboard")
        return "Login Gagal", 401
    
    return """
    <html><body>
    <h1>Login Panel</h1>
    <form method="POST">
        <input type="hidden" name="csrf_token" value="dummy_csrf_token_123">
        <input type="text" name="username" placeholder="Username"><br>
        <input type="password" name="password" placeholder="Password"><br>
        <button type="submit">Login</button>
    </form>
    </body></html>
    """

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")
    return "<h1>Dashboard Admin</h1><a href='/admin/upload'>Upload File</a>"

# ─── TAHAP 4 & 5: FORM UPLOAD & GERBANG VULN ─────────────────────────
@app.route("/admin/upload", methods=["GET", "POST"])
def upload():
    if "user" not in session:
        return redirect("/login")
        
    if request.method == "POST":
        file = request.files.get("file_konten") # <-- Sesuaikan dengan form HTML
        if not file or file.filename == "":
            return "File kosong", 400
            
        # Simulasi G-A: Ekstensi dipertahankan, G-B: Nama tidak di-rename
        filename = file.filename
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        try:
            # Simulasi G-C: Direktori writable
            file.save(filepath)
            return f"Upload sukses! File disimpan di: /uploads/{filename}"
        except Exception as e:
            # Simulasi error filesystem
            return f"mkdir(): Permission denied - {str(e)}", 500

    return """
    <html><body>
    <h2>Upload File Konten</h2>
    <form method="POST" enctype="multipart/form-data">
        <input type="file" name="file_konten">
        <button type="submit">Upload</button>
    </form>
    </body></html>
    """

# ─── TAHAP 8: VERIFIKASI EKSEKUSI (Simulasi PHP) ─────────────────────
@app.route("/uploads/<path:filename>")
def serve_upload(filename):
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    if not os.path.exists(filepath):
        return "404 Not Found", 404
        
    # Simulasi perilaku server PHP
    if filename.endswith(".php") or filename.endswith(".phtml"):
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        # A-1: Cari marker dinamis (P-xxxxxx-)
        import re
        m = re.search(r"P-[a-z0-9]{6}-", content)
        if m:
            return f"{m.group(0)}1337-Linux-www-data", 200, {"Content-Type": "text/html"}
            
        # Probe baru: <?php echo 7*191; ?>
        if "7*191" in content:
            return "1337", 200, {"Content-Type": "text/html"}

        # Kalau isinya file kustom user yang di-echo
        if "echo" in content:
            return "FILE-KUSTOM-DIEKSEKUSI", 200, {"Content-Type": "text/html"}
            
        # Kalau file manager biasa
        if "echo" in content:
            return "P-1337-Linux-www-data", 200, {"Content-Type": "text/html"}
            
        return "File PHP dieksekusi tapi kosong", 200, {"Content-Type": "text/html"}
        
    # Kalau file statis (.txt, .jpg)
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route("/admin/index.php")
def admin_index():
    if "user" not in session:
        return redirect("/login")
        
    act = request.args.get("act", "menu")
    
    # Simulasi berbagai halaman action
    if act == "menu":
        return "<h1>Menu Admin</h1><a href='?act=upload'>Upload File</a> | <a href='?act=list'>List Konten</a>"
    elif act == "list":
        return "<h1>Daftar Konten</h1><p>Data konten AI...</p>"
    elif act == "upload":
        # Ini halaman yang kita cari!
        return """
        <html><body>
        <h2>Upload File Konten</h2>
        <form method="POST" enctype="multipart/form-data" action="/admin/upload">
            <input type="file" name="file_konten">
            <button type="submit">Upload</button>
        </form>
        </body></html>
        """
    elif act == "delete":
        return "Akses Ditolak: Anda bukan Super Admin", 403
    else:
        return "Action tidak ditemukan", 404
    
if __name__ == "__main__":
    print(f"[*] Mock Server berjalan di http://127.0.0.1:8080")
    print(f"[*] Direktori upload: {UPLOAD_FOLDER}")
    app.run(host="127.0.0.1", port=8080, debug=True)