#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Panel Checker
=============
Tool lokal untuk mengecek banyak link panel satu per satu, lalu
mengklasifikasikan tiap link ke dalam 5 kategori:

    1. page is panel
    2. page tampil - bukan panel
    3. page tampil - tidak bisa login
    4. page blank/error
    5. page gagal koneksi (perlu diulang)

Memakai Playwright (browser sungguhan / Chromium headless), jadi halaman
PHP biasa maupun yang di-render JavaScript sama-sama ditangani dengan benar.

Cara pakai (lihat README.md untuk detail):
    python panel_checker.py --links links.txt
    python panel_checker.py --auth  links-auth.txt
    python panel_checker.py --links links.txt --auth links-auth.txt

Opsi lain:
    --self-test     uji parser & dedup tanpa membuka browser
    --reset-dedup   kosongkan database dedup (dedup.db)

Catatan: catatan "sudah pernah dicek" kini disimpan di database SQLite
"dedup.db" (bawaan Python, dibuat otomatis). File lama "sudah-dicek.txt"
diimpor sekali secara otomatis lalu dibiarkan sebagai cadangan.
"""

import argparse
import os
import re
import sys
import sqlite3
import tempfile
import time
import queue
import multiprocessing as mp
from urllib.parse import urlsplit, urlunsplit

# ==========================================================================
# ============================  KONFIGURASI  ===============================
# ==========================================================================
# Semua yang mungkin perlu kamu ubah ada di sini. Logika di bawah tidak
# perlu disentuh untuk kalibrasi biasa.

# --- File ---------------------------------------------------------------
# (UPDATE-15112026) Catatan "sudah dicek" PINDAH dari file teks ke database
# SQLite (dedup.db). Alasannya: file teks dibaca seluruhnya tiap run sehingga
# makin berat seiring data menumpuk; SQLite cukup cek per-URL lewat index (cepat,
# tak perlu memuat semua baris ke memori). sqlite3 sudah bawaan Python -- tidak
# perlu install apa pun, dedup.db dibuat otomatis saat pertama kali jalan.
DEDUP_DB     = "dedup.db"           # database catatan link yang sudah dicek
DEDUP_FILE   = "sudah-dicek.txt"    # file LAMA; dipakai sekali untuk migrasi ke dedup.db
REPORT_FILE  = "report.txt"         # laporan hasil
SEPARATE_FILES = False             # True = tulis file terpisah per kategori,
                                   # False = satu report.txt berisi semua bagian

# Apakah link yang berakhir "blank/error" ikut dicatat ke sudah-dicek.txt?
#   False = TIDAK dicatat -> dicoba lagi lain kali (mis. situs sempat down)
#   True  = dicatat       -> tidak akan dicek ulang
RECORD_BLANK_IN_DEDUP = True

# Apakah link 'gagal koneksi' ikut dicatat ke sudah-dicek.txt?
#   (POIN 1) Default sekarang False: gagal koneksi sering BERSIFAT SEMENTARA
#   (internet putus sesaat, server timeout). Kalau dicatat, link yang
#   sebenarnya baik-baik saja akan dilewati SELAMANYA. Biarkan False supaya
#   link gagal koneksi otomatis dicoba lagi pada run berikutnya.
RECORD_CONN_IN_DEDUP = False

# --- Browser / navigasi -------------------------------------------------
HEADLESS        = True
NAV_TIMEOUT_MS  = 12000   # batas waktu membuka 1 halaman (ms)
AFTER_LOGIN_WAIT_MS = 2500  # jeda menunggu halaman setelah submit login (ms)
MAX_STEPS_PER_LINK  = 40    # pengaman keras: batas langkah penelusuran 1 link

# Abaikan error sertifikat HTTPS (mis. panel dengan sertifikat self-signed).
#   (POIN 13) Dibuat sebagai opsi. Set False bila panel target bersertifikat
#   valid dan kamu ingin lebih aman terhadap man-in-the-middle. Untuk lab
#   dengan banyak panel self-signed, True memang lebih praktis.
IGNORE_HTTPS_ERRORS = True

# --- Deteksi putus koneksi (internet mati di tengah jalan) --------------
# Gagal membuka halaman TIDAK memicu naik-path (supaya tidak macet menunggu
# timeout berulang). Halaman yang gagal dibuka ditandai "gagal koneksi".
CONN_RETRIES          = 1      # percobaan ulang cepat saat gagal membuka
CONN_RETRY_WAIT_MS    = 1500   # jeda antar percobaan ulang (ms)
CONSECUTIVE_CONN_LIMIT = 250   # berhenti otomatis bila sekian link BERUNTUN gagal koneksi

# (POIN 4) Batas waktu total menelusuri 1 link DI DALAM proses pekerja.
# Harus LEBIH KECIL dari HARD_LINK_TIMEOUT_SEC supaya anggaran internal ini
# yang memicu lebih dulu (menutup halaman dengan rapi), bukan pembunuhan paksa.
PER_LINK_BUDGET_SEC   = 60

# (POIN 4) Batas waktu KERAS per link di tingkat proses -- HARUS > PER_LINK_BUDGET_SEC.
# Kalau pekerja benar-benar membeku (mis. goto macet di server diam total)
# sampai melewati batas ini, proses pekerja DIBUNUH PAKSA lalu dihidupkan ulang,
# link ditandai 'gagal koneksi', program lanjut. Ini jaring pengaman terakhir
# agar program tidak pernah stuck selamanya.
HARD_LINK_TIMEOUT_SEC = 90

# Jumlah pekerja paralel (browser berjalan bersamaan).
#   16GB RAM -> 6 ; 32GB RAM + 4C/8T (mis. i7-1185G7) -> 8 aman, 10-12 bila
#   CPU/RAM dipantau masih longgar. Di atas ~12 hasilnya menurun (bottleneck CPU).
PARALLEL_WORKERS = 12

# (POIN 10) Daur-ulang context browser tiap sekian link untuk mencegah memori
# Chromium membengkak seiring waktu (DOM cache / JS heap). 0 = tidak pernah.
RECYCLE_EVERY = 75

# --- Logic 1: blank vs tampil ------------------------------------------
# Halaman dianggap BLANK bila gagal dibuka/timeout, ATAU teks yang benar-benar
# terlihat (innerText body, bukan HTML mentah) lebih pendek dari ambang ini.
BLANK_MIN_VISIBLE_TEXT = 30   # karakter

# --- Logic 2: deteksi panel (sistem skor) ------------------------------
# Halaman = panel bila total skor >= PANEL_SCORE_THRESHOLD.
PANEL_SCORE_THRESHOLD = 5

# Bobot tiap penanda. Naik/turunkan sesuai hasil kalibrasi di panel asli.
PANEL_WEIGHTS = {
    "logout":        3,   # penanda PALING kuat: ada tombol/link logout
    "keyword_title": 2,   # kata kunci panel muncul di <title>
    "keyword_body":  2,   # kata kunci panel muncul di teks halaman
    "has_select":    1,   # ada dropdown <select>
    "many_checkbox": 1,   # ada >= 2 checkbox
    "action_button": 2,   # ada tombol aksi khas panel (Save/Apply/dst)
    "link_action":   2,   # ada kata khas di tag <a> (teks/href)
    "has_canvas":    1,   # ada <canvas> (indikasi grafik/metrik) [lemah]
    "metric_pattern":1,   # ada pola angka+persen (indikasi kartu metrik) [lemah]
    "fm_keyword":    2,   # ada kata khas file-manager (root/public_html)
    "placeholder_hint":1, # ada placeholder input mengandung file/folder/dir
    # (UPDATE-16112026) penanda khusus panel FILE-MANAGER / shell
    "symbolic_perms": 2,  # KUAT: pola izin Unix drwxr-xr-x (khas listing file)
    "file_action_text": 2,# KUAT: teks "New File"/"Create Folder"/dst
    "file_action_link": 2,# KUAT: href ?act=delete / ?action=upload / dst
    "dir_param":      2,   # KUAT: href ?dir= / ?path= (navigasi direktori)
    "upload_form":    2,   # LEMAH: ada <input type=file> (umum, tak cukup sendirian)
    "table_struct":   1,   # LEMAH: <table> + teks "size" + "date" (listing)
    "sys_path":       1,   # LEMAH: jejak path sistem /var/www /home/ /etc/
}

# (1) NAMA PRODUK panel -- sering muncul juga di teks MARKETING hosting.
#     Jadi penanda KUAT hanya bila ada di <title>; di body dihitung kata-utuh
#     dan TIDAK cukup sendirian untuk mengecap panel.
PANEL_NAME_KEYWORDS = [
    "cpanel", "control panel", "plesk", "directadmin", "phpmyadmin", "webmail",
]
# (2) KATA TEKNIS -- perintah & kode izin file; hampir hanya ada di panel asli.
#     Penanda KUAT walau muncul di body.
PANEL_STRONG_KEYWORDS = [
    "chmod", "chown", "0777", "0775", "0755", "0644", "0640", "0600",
]
# Gabungan (untuk kompatibilitas/referensi).
PANEL_KEYWORDS = PANEL_NAME_KEYWORDS + PANEL_STRONG_KEYWORDS

# Teks tombol/link yang berarti logout.
LOGOUT_WORDS = []
# Teks tombol aksi khas panel.
ACTION_WORDS = [">>", "permissions", "chmod"]
# Kata khas aksi/link panel yang dicek khusus di tag <a> (teks + href).
# (UPDATE-16112026) ditambah kata PANJANG tak ambigu. Singkatan (del/ren/mv/up)
# & kata umum (copy/move/view/save) SENGAJA tidak dipakai karena pencocokan di
# sini berbasis SUBSTRING -> "copy" akan cocok dengan "copyright", "up" dengan
# "signup/support", dll -> false positive.
LINK_WORDS = ["delete", "rename", "edit", "touch", "chmod", "download file",
              "download", "upload", "compress", "extract", "unzip"]
MANY_CHECKBOX_MIN = 5   # jumlah checkbox minimal untuk dihitung "many_checkbox"

# Kata khas file-manager panel (dicek sebagai kata utuh, tidak case-sensitive).
FILEMANAGER_KEYWORDS = ["root", "public_html", "wwwroot", "htdocs", "file manager", "filemanager"]
# Subset penanda KUAT. "root" DIKECUALIKAN karena sering muncul di marketing
# ("SSH root access") -> tetap menambah skor, tapi tak cukup sendirian.
FM_STRONG_KEYWORDS = {"public_html", "wwwroot", "htdocs", "file manager", "filemanager"}

# Kata yang bila muncul di placeholder input menambah skor (tidak case-sensitive).
PLACEHOLDER_WORDS = ["file", "folder", "dir"]

# (UPDATE-16112026) Penanda khusus panel FILE-MANAGER / shell -----------------
# Teks aksi khas file-manager (penanda KUAT). Dicek sebagai frasa di teks halaman.
FILE_ACTION_TEXT = ["new file", "create folder", "new folder", "create file",
                    "create new file", "create new folder"]
# Parameter URL aksi file (penanda KUAT) -> hanya bila aksinya spesifik file.
#   contoh: ?act=delete, ?action=upload, ?do=rename, ?mode=chmod
FILE_ACTION_PARAMS  = ["act", "action", "do", "mode", "op"]
FILE_ACTION_VERBS   = ["delete", "rename", "upload", "chmod",
                       "mkdir", "rmdir", "newfile", "newfolder", "paste"]
# Parameter navigasi direktori (penanda KUAT). '?p=' SENGAJA TIDAK dipakai
# karena itu permalink default WordPress (?p=123) & pagination umum.
DIR_PARAMS = ["dir", "path"]
# Jejak path sistem (sinyal LEMAH).
SYS_PATH_HINTS = ["/var/www", "/home/", "/etc/", "/usr/", "/public_html"]
# Pola izin Unix di listing file-manager, mis. "drwxr-xr-x" (penanda KUAT).
# Dibatasi oleh spasi/kurung agar tidak salah tangkap di tengah kata.
PERM_RE = re.compile(r"(?:^|[\s(])[dl-][rwxsStT-]{9}(?:[\s)+.]|$)", re.M)

# (UPDATE-16112026) Frasa halaman ERROR yang disajikan ber-status 200 (soft).
# Status HTTP asli (3xx/4xx/5xx) sudah ditangani oleh gerbang 2xx; daftar ini
# menangkap error yang server-nya nakal mengirim 200. Frasa dibuat spesifik
# supaya tidak salah tangkap di panel asli.
SOFT_ERROR_PHRASES = [
    "page not found", "halaman tidak ditemukan", "error 404", "404 not found",
    "internal server error", "502 bad gateway", "bad gateway",
    "503 service unavailable", "service unavailable",
    "service temporarily unavailable", "temporarily unavailable",
    "account suspended", "this account has been suspended",
    "error establishing a database connection",
    "bandwidth limit exceeded", "403 forbidden", "access forbidden",
]

# --- Deteksi "Index of" (listing direktori Apache) ---------------------
# Halaman "Index of /..." bukan panel; tool akan melewatinya (tidak mengisi
# field) dan langsung naik path. Penanda dicek di <title> dan heading halaman,
# tidak case-sensitive.
INDEX_OF_MARKERS = ["index of"]

# --- Deteksi form bukan-login (kotak pencarian / langganan newsletter) --
# (POIN 6) Form 1-field pada halaman biasa sering berupa search box atau
# newsletter. Field tunggal yang mengandung petunjuk ini TIDAK dianggap
# gerbang login (supaya tidak dianggap form login).
SEARCH_NEWS_HINTS = [
    "search", "cari", "pencarian", "query",
    "newsletter", "subscribe", "langganan", "berlangganan",
]

# --- Logic 6/7: deteksi login berhasil ---------------------------------
# Setelah submit, login dianggap GAGAL bila salah satu kata error ini muncul.
LOGIN_ERROR_WORDS = [
    "login failed", "incorrect password", "invalid username",
    "invalid login", "incorrect username", "access denied",
    "password salah", "login gagal", "username atau kata sandi salah",
]

# Cara mengenali kolom password — tidak hanya type=password, tapi juga kolom
# yang jelas password walau di-render type=text (mis. WP Engine).
PASSWORD_SELECTOR = ("input[type=password], input[autocomplete='current-password'], "
                     "input[id*='pass' i], input[name*='pass' i], input[name*='pwd' i]")

# ==========================================================================
# ===========================  LABEL KATEGORI  =============================
# ==========================================================================
L_PANEL   = "page is panel"
L_NOPANEL = "page tampil - bukan panel"
L_NOLOGIN = "page tampil - tidak bisa login"
L_BLANK   = "page blank/error"
L_CONN    = "page gagal koneksi (perlu diulang)"   # internet putus / situs tak terjangkau

# Urutan prioritas (indeks kecil = menang). Dipakai saat satu penelusuran
# menyentuh lebih dari satu keadaan. L_CONN tidak ikut di sini karena ia
# langsung menghentikan penelusuran link itu (bukan hasil akhir normal).
PRIORITY = [L_PANEL, L_NOLOGIN, L_NOPANEL, L_BLANK]

# Urutan tampil di laporan & ringkasan (termasuk L_CONN di akhir).
REPORT_ORDER = [L_PANEL, L_NOLOGIN, L_NOPANEL, L_BLANK, L_CONN]


# ==========================================================================
# =========================  PARSING FILE INPUT  ===========================
# ==========================================================================
def normalize_url(url: str) -> str:
    """Seragamkan URL untuk perbandingan dedup.
    - host dibuat huruf kecil
    - trailing slash pada path dihapus (kecuali root)
    - fragment (#...) dibuang
    Baris yang tidak bisa diurai dikembalikan string kosong (biar dilewati)."""
    url = url.strip()
    if not url:
        return ""
    if "://" not in url:
        url = "https://" + url
    try:
        parts = urlsplit(url)
    except ValueError:
        return ""
    scheme = parts.scheme.lower() or "https"
    netloc = parts.netloc.lower()
    path = parts.path or ""
    if path.endswith("/"):
        path = path.rstrip("/")   # "/a/" -> "/a" ; "/" -> ""
    # fragment dibuang; query dipertahankan
    return urlunsplit((scheme, netloc, path, parts.query, ""))


def parse_links_file(path: str):
    """File tanpa kredensial: satu link per baris.
    Mengembalikan list of dict: {url, creds:None, from_auth:False}
    """
    entries = []
    if not os.path.exists(path):
        print(f"[!] File tidak ditemukan: {path}")
        return entries
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            entries.append({"url": line, "creds": None, "from_auth": False})
    return entries


def parse_auth_file(path: str):
    """File dengan kredensial, format SATU BARIS per entri. Dua jenis:

        https://panel.com/xxx:username:password   (username + password)
        https://panel.com/xxx---password          (password saja)

    Jenis password-saja memakai pemisah '---' (UPDATE-2610). Dicek lebih dulu,
    lalu dipecah dari '---' TERAKHIR. Password tidak boleh mengandung '---',
    jadi password boleh memuat ':' pada jenis ini.

    Jenis username+password: dipecah dari KANAN dengan ':' agar 'https://' dan
    port (mis. host:8080) di dalam URL tidak ikut terpotong. Password di sini
    tidak boleh mengandung ':'.

    Baris tanpa pola kredensial tetap diproses (creds=None).
    creds untuk password-saja = ("", password); creds 2-field = (user, password).
    Mengembalikan list of dict: {url, creds:(user,pass)|None, from_auth:True}
    """
    entries = []
    if not os.path.exists(path):
        print(f"[!] File tidak ditemukan: {path}")
        return entries
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            url, creds = line, None
            if "---" in line:                        # (UPDATE-2610) password saja
                url_part, pw = line.rsplit("---", 1)
                if url_part.strip() and pw.strip():
                    url = url_part.strip()
                    creds = ("", pw.strip())
            else:
                parts = line.rsplit(":", 2)          # ambil 2 ':' terakhir
                if len(parts) == 3 and "://" in parts[0]:
                    url = parts[0].strip()
                    creds = (parts[1].strip(), parts[2].strip())
            entries.append({"url": url, "creds": creds, "from_auth": True})
    return entries


# ==========================================================================
# ===========================  DEDUP (catatan)  ============================
# ==========================================================================
# (UPDATE-15112026) Dedup sekarang pakai SQLite. Tabel 'dedup' berisi:
#   url        TEXT  (kunci utama, URL sudah dinormalisasi)
#   mark       TEXT  (opsional, mis. 'gagal-koneksi')
#   checked_at TEXT  (kapan dicek, "YYYY-MM-DD HH:MM:SS")
def open_dedup(db_path: str):
    """Buka/boot database dedup. File dibuat otomatis bila belum ada."""
    conn = sqlite3.connect(db_path, timeout=30)
    # WAL: baca & tulis lebih lancar, lebih tahan terhadap penghentian mendadak.
    try:
        conn.execute("PRAGMA journal_mode=WAL")
    except Exception:
        pass
    conn.execute("""CREATE TABLE IF NOT EXISTS dedup (
        url        TEXT PRIMARY KEY,
        mark       TEXT,
        checked_at TEXT
    )""")
    conn.commit()
    return conn


def dedup_count(conn) -> int:
    try:
        return conn.execute("SELECT COUNT(*) FROM dedup").fetchone()[0]
    except Exception:
        return 0


def dedup_contains(conn, url_norm: str) -> bool:
    """True bila URL sudah pernah dicek (lookup per-URL lewat index -- cepat)."""
    cur = conn.execute("SELECT 1 FROM dedup WHERE url=? LIMIT 1", (url_norm,))
    return cur.fetchone() is not None


def dedup_add(conn, url_norm: str, mark: str = None):
    """Catat 1 URL sudah dicek. INSERT OR IGNORE -> aman bila sudah ada."""
    conn.execute(
        "INSERT OR IGNORE INTO dedup(url, mark, checked_at) VALUES (?,?,?)",
        (url_norm, mark, time.strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()


def dedup_reset(conn):
    conn.execute("DELETE FROM dedup")
    conn.commit()
    try:
        conn.execute("VACUUM")   # kecilkan ukuran file setelah dikosongkan
    except Exception:
        pass


def migrate_txt_to_db(conn, txt_path: str) -> int:
    """Impor sekali dari sudah-dicek.txt LAMA ke dedup.db.
    Hanya berjalan bila tabel masih KOSONG dan file teksnya ada. File teks
    TIDAK dihapus (dibiarkan sebagai cadangan). Mengembalikan jumlah baris impor."""
    if dedup_count(conn) > 0 or not os.path.exists(txt_path):
        return 0
    rows = []
    with open(txt_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t", 1)
            n = normalize_url(parts[0])
            if n:
                mark = parts[1] if len(parts) > 1 else None
                rows.append((n, mark, None))
    if rows:
        conn.executemany(
            "INSERT OR IGNORE INTO dedup(url, mark, checked_at) VALUES (?,?,?)",
            rows)
        conn.commit()
    return len(rows)


# ==========================================================================
# =======================  UTIL PATH (naik induk)  =========================
# ==========================================================================
def parent_url(url: str):
    """Potong 1 segmen path paling belakang.
    Mengembalikan URL induk, atau None bila naik lagi hanya menyisakan domain
    utama (domain telanjang TIDAK ikut dicek).
    Contoh: situs.com/a/b/c -> situs.com/a/b -> situs.com/a -> None
            (berhenti di path terakhir '/a'; situs.com tidak dicek)
    """
    parts = urlsplit(url)
    path = parts.path or "/"
    segs = [s for s in path.split("/") if s != ""]
    # <=1 segmen artinya naik lagi = domain telanjang -> berhenti (jangan cek domain)
    if len(segs) <= 1:
        return None
    segs = segs[:-1]
    new_path = "/" + "/".join(segs)
    # query & fragment dibuang saat naik path
    return urlunsplit((parts.scheme, parts.netloc, new_path, "", ""))


# ==========================================================================
# ======================  PEMERIKSAAN HALAMAN (DOM)  =======================
# ==========================================================================
def open_page(page, url: str):
    """Buka URL. Mengembalikan (ok, status, visible_text).
    ok=False bila gagal total (timeout/error jaringan) SETELAH percobaan ulang.
    Kegagalan di sini berarti 'gagal koneksi' -- penelusuran TIDAK naik path."""
    attempts = 1 + max(0, CONN_RETRIES)
    for i in range(attempts):
        try:
            resp = page.goto(url, timeout=NAV_TIMEOUT_MS, wait_until="commit")
            try:
                page.wait_for_load_state("networkidle", timeout=4000)
            except Exception:
                pass  # tidak semua halaman mencapai networkidle; abaikan
            status = resp.status if resp else 0
            try:
                text = page.inner_text("body", timeout=3000)
            except Exception:
                text = ""
            return True, status, (text or "")
        except Exception:
            if i < attempts - 1:
                try:
                    page.wait_for_timeout(CONN_RETRY_WAIT_MS)
                except Exception:
                    pass
                continue
            return False, 0, ""
    return False, 0, ""


def is_blank(page, ok: bool, status: int, text: str) -> bool:
    """Logic 1: halaman blank bila gagal dibuka, atau teks terlihat terlalu
    pendek DAN tidak ada elemen form/input. Status HTTP error (>=400) TIDAK
    otomatis blank bila ada konten. Halaman dengan form/input (mis. gerbang
    login yang minim teks) tidak dianggap blank."""
    if not ok:
        return True
    if len(text.strip()) >= BLANK_MIN_VISIBLE_TEXT:
        return False
    # teks pendek: cek apakah ada input/form yang terlihat -> bukan blank
    try:
        if page.locator("input, textarea, select, form").count() > 0:
            return False
    except Exception:
        pass
    return True


# ---------------- Ekstraksi DOM cepat (satu page.evaluate) --------------
# (POIN 9) Dulu tiap pengecekan me-loop loc.nth(i) hingga ratusan kali =>
# ratusan panggilan IPC sinkron yang sangat lambat. Sekarang semua teks/href
# diambil SEKALI JALAN lewat JavaScript di dalam browser.
def _anchor_blobs(page):
    """Semua <a> sebagai list string 'teks href' (huruf kecil), satu evaluate."""
    try:
        return page.evaluate(
            "() => Array.from(document.querySelectorAll('a')).slice(0,400)"
            ".map(a => ((a.innerText||'') + ' ' + (a.getAttribute('href')||''))"
            ".toLowerCase())") or []
    except Exception:
        return []


def _element_texts(page, tags):
    """Teks (atau value utk input) semua elemen pada daftar tag, satu evaluate."""
    sel = ",".join(tags)
    try:
        return page.evaluate(
            "(sel) => Array.from(document.querySelectorAll(sel)).slice(0,400)"
            ".map(e => (e.tagName.toLowerCase()==='input'"
            " ? (e.getAttribute('value')||'') : (e.innerText||'')).toLowerCase())",
            sel) or []
    except Exception:
        return []


def _placeholder_texts(page):
    """Semua atribut placeholder (huruf kecil), satu evaluate."""
    try:
        return page.evaluate(
            "() => Array.from(document.querySelectorAll('input[placeholder],"
            " textarea[placeholder]')).slice(0,120)"
            ".map(e => (e.getAttribute('placeholder')||'').toLowerCase())") or []
    except Exception:
        return []


# (UPDATE-16112026) helper deteksi panel FILE-MANAGER / shell
_FILE_ACTION_RE = re.compile(
    r"[?&](?:" + "|".join(FILE_ACTION_PARAMS) + r")="
    r"(?:" + "|".join(FILE_ACTION_VERBS) + r")(?![a-z])")
_DIR_PARAM_RE = re.compile(r"[?&](?:" + "|".join(DIR_PARAMS) + r")=")


def _has_file_action_link(page):
    """href <a> memuat ?param=verb aksi file spesifik (mis. ?act=delete)."""
    for blob in _anchor_blobs(page):
        m = _FILE_ACTION_RE.search(blob)
        if m:
            return m.group(0)
    return None


def _has_dir_param(page):
    """href <a> memuat ?dir= / ?path= (navigasi direktori file-manager)."""
    for blob in _anchor_blobs(page):
        m = _DIR_PARAM_RE.search(blob)
        if m:
            return m.group(0)
    return None


def detect_panel(page, text: str):
    """Logic 2: kembalikan (is_panel, skor, rincian).

    Halaman dicap panel HANYA bila skor >= ambang DAN ada minimal satu PENANDA
    KUAT (sinyal khas panel asli). Sinyal LEMAH (select, checkbox, %, canvas,
    placeholder, nama produk di body, kata 'root') hanya menambah skor dan tak
    pernah cukup sendirian -- supaya halaman marketing hosting tidak keliru.
    """
    score = 0
    hits = []
    strong = False          # ada minimal satu penanda kuat?
    low = text.lower()
    try:
        title = (page.title() or "").lower()
    except Exception:
        title = ""

    # --- PENANDA KUAT ---------------------------------------------------
    m = _has_text_element(page, LOGOUT_WORDS)
    if m:
        score += PANEL_WEIGHTS["logout"]; hits.append(f"logout='{m}'"); strong = True

    nt = next((k for k in PANEL_NAME_KEYWORDS if k in title), None)
    if nt:
        score += PANEL_WEIGHTS["keyword_title"]; hits.append(f"name_title='{nt}'"); strong = True

    mt = next((k for k in FILEMANAGER_KEYWORDS if k in title), None)
    if mt:
        score += PANEL_WEIGHTS["keyword_title"]; hits.append(f"keyword_title='{mt}'"); strong = True

    sb = next((k for k in PANEL_STRONG_KEYWORDS if k in low), None)
    if not sb:
        sb = _has_link_substr(page, PANEL_STRONG_KEYWORDS)
    if sb:
        score += PANEL_WEIGHTS["keyword_body"]; hits.append(f"strong_body='{sb}'"); strong = True

    m = _has_text_element(page, ACTION_WORDS, tags=("button", "input"))
    if m:
        score += PANEL_WEIGHTS["action_button"]; hits.append(f"action_button='{m}'"); strong = True

    fm_word = next((kw for kw in FILEMANAGER_KEYWORDS
                    if re.search(r"\b" + re.escape(kw.lower()) + r"\b", low)), None)
    if not fm_word:
        fm_word = _has_link_keyword(page, FILEMANAGER_KEYWORDS)
    if fm_word:
        score += PANEL_WEIGHTS["fm_keyword"]; hits.append(f"fm_keyword='{fm_word}'")
        if fm_word in FM_STRONG_KEYWORDS:
            strong = True

    # --- SINYAL LEMAH (menambah skor, tak pernah jadi penanda kuat) -----
    nb = next((k for k in PANEL_NAME_KEYWORDS
               if re.search(r"\b" + re.escape(k) + r"\b", low)), None)
    if nb:
        score += PANEL_WEIGHTS["keyword_body"]; hits.append(f"name_body='{nb}'")

    try:
        if page.locator("select").count() > 0:
            score += PANEL_WEIGHTS["has_select"]; hits.append("has_select")
    except Exception:
        pass

    try:
        if page.locator("input[type=checkbox]").count() >= MANY_CHECKBOX_MIN:
            score += PANEL_WEIGHTS["many_checkbox"]; hits.append("many_checkbox")
    except Exception:
        pass

    ml = _has_link_substr(page, LINK_WORDS)
    if ml:
        score += PANEL_WEIGHTS["link_action"]; hits.append(f"link_action='{ml}'")

    try:
        if page.locator("canvas").count() > 0:
            score += PANEL_WEIGHTS["has_canvas"]; hits.append("has_canvas")
    except Exception:
        pass

    mp_ = re.search(r"(?<!\d)(?:100|\d{1,2})(?:[.,]\d+)?\s*%", text)
    if mp_:
        score += PANEL_WEIGHTS["metric_pattern"]; hits.append(f"metric_pattern='{mp_.group()}'")

    ph = _has_placeholder_hint(page, PLACEHOLDER_WORDS)
    if ph:
        score += PANEL_WEIGHTS["placeholder_hint"]; hits.append(f"placeholder_hint='{ph}'")

    # --- (UPDATE-16112026) penanda FILE-MANAGER / shell --------------------
    # KUAT: pola izin Unix (drwxr-xr-x) di teks listing
    if PERM_RE.search(text):
        score += PANEL_WEIGHTS["symbolic_perms"]; hits.append("symbolic_perms"); strong = True

    # KUAT: teks aksi khas file-manager ("New File"/"Create Folder"/dst)
    fat = next((w for w in FILE_ACTION_TEXT if w in low), None)
    if fat:
        score += PANEL_WEIGHTS["file_action_text"]; hits.append(f"file_action_text='{fat}'"); strong = True

    # KUAT: href ?act=delete / ?action=upload / dst (aksi file via URL)
    fal = _has_file_action_link(page)
    if fal:
        score += PANEL_WEIGHTS["file_action_link"]; hits.append(f"file_action_link='{fal}'"); strong = True

    # KUAT: href ?dir= / ?path= (navigasi direktori)
    dp = _has_dir_param(page)
    if dp:
        score += PANEL_WEIGHTS["dir_param"]; hits.append(f"dir_param='{dp}'"); strong = True

    # LEMAH: ada <input type=file> (upload). Umum -> tak buka gerbang sendirian.
    try:
        if page.locator("input[type=file]").count() > 0:
            score += PANEL_WEIGHTS["upload_form"]; hits.append("upload_form")
    except Exception:
        pass

    # LEMAH: <table> + teks "size" + "date" (ciri tabel listing file)
    try:
        if ("size" in low and "date" in low and page.locator("table").count() > 0):
            score += PANEL_WEIGHTS["table_struct"]; hits.append("table_struct")
    except Exception:
        pass

    # LEMAH: jejak path sistem (/var/www, /home/, dst)
    sp = next((p for p in SYS_PATH_HINTS if p in low), None)
    if sp:
        score += PANEL_WEIGHTS["sys_path"]; hits.append(f"sys_path='{sp}'")

    is_panel = (score >= PANEL_SCORE_THRESHOLD) and strong
    if score >= PANEL_SCORE_THRESHOLD and not strong:
        hits.append("(skor cukup TAPI tanpa penanda kuat -> bukan panel)")
    return (is_panel, score, hits)


def _has_link_substr(page, words):
    """Kembalikan kata (substring) yang muncul di teks atau href <a>.
    Satu panggilan page.evaluate() -- jauh lebih cepat dari loop loc.nth()."""
    lw = [w.lower() for w in words if w]
    for blob in _anchor_blobs(page):
        for w in lw:
            if w in blob:
                return w
    return None


def _has_link_keyword(page, words):
    """Kembalikan kata (kata utuh) yang muncul di teks atau href <a>."""
    pats = [(re.compile(r"\b" + re.escape(w.lower()) + r"\b"), w) for w in words]
    for blob in _anchor_blobs(page):
        for p, w in pats:
            if p.search(blob):
                return w
    return None


def _has_placeholder_hint(page, words):
    """Kembalikan kata yang muncul di salah satu atribut placeholder."""
    low_words = [w.lower() for w in words if w]
    for ph in _placeholder_texts(page):
        for w in low_words:
            if w in ph:
                return w
    return None


def _has_text_element(page, words, tags=("button", "a")):
    """Kembalikan kata (substring) yang muncul di teks elemen (atau value input).
    Mengambil semua teks elemen sekali jalan via page.evaluate()."""
    lw = [w.lower() for w in words if w]
    if not lw:
        return None
    for val in _element_texts(page, tags):
        for w in lw:
            if w in val:
                return w
    return None


# Penanda teks khas halaman admin WordPress (wp-admin).
WP_ADMIN_TEXT = ["screen options", "collapse menu"]

def is_wp_admin(page, text: str) -> bool:
    """True hanya bila halaman benar-benar area admin WordPress (wp-admin).

    Dinilai dari ISI halaman, BUKAN dari URL. Alamat yang mengandung
    '/wp-admin' TIDAK cukup -- server bisa menyajikan halaman apa pun di
    alamat itu (mis. homepage marketing di /wp-admin/user-new.php saat belum
    login). Penanda di bawah (#adminmenu, body.wp-admin, teks "Screen Options"/
    "Collapse menu") hanya muncul setelah benar-benar masuk ke dashboard admin.
    """
    low = text.lower()
    try:
        # #adminmenu / body.wp-admin HANYA ada di halaman admin, bukan front-end
        if page.locator("#adminmenu, #adminmenuwrap, body.wp-admin").count() > 0:
            return True
    except Exception:
        pass
    return any(t in low for t in WP_ADMIN_TEXT)


def is_index_of(page, text: str) -> bool:
    """True bila halaman adalah listing direktori 'Index of ...'.
    Dicek di <title> dan beberapa heading awal, tidak case-sensitive."""
    try:
        title = (page.title() or "").lower()
    except Exception:
        title = ""
    for m in INDEX_OF_MARKERS:
        if m in title:
            return True
    # heading h1/h2 (Apache autoindex memakai <h1>Index of /...</h1>)
    try:
        heads = page.locator("h1, h2")
        n = min(heads.count(), 5)
        for i in range(n):
            try:
                h = (heads.nth(i).inner_text(timeout=500) or "").lower()
            except Exception:
                h = ""
            if any(m in h for m in INDEX_OF_MARKERS):
                return True
    except Exception:
        pass
    return False


# ---------------- Form login ------------------------------------------
def _is_search_or_news(el):
    """(POIN 6) True bila field tunggal ini tampak sebagai kotak pencarian
    atau langganan newsletter, bukan gerbang login."""
    try:
        t = (el.get_attribute("type") or "").lower()
        if t == "search":
            return True
        nm = (el.get_attribute("name") or "").lower()
        blob = " ".join([
            nm,
            (el.get_attribute("id") or ""),
            (el.get_attribute("placeholder") or ""),
            (el.get_attribute("aria-label") or ""),
            (el.get_attribute("class") or ""),
        ]).lower()
    except Exception:
        return False
    if any(h in blob for h in SEARCH_NEWS_HINTS):
        return True
    if nm == "q":            # nama 'q' lazim untuk kotak pencarian
        return True
    return False


def find_login_form(page):
    """Logic 4 & 5. Kembalikan dict info form login atau None.
    info = {scope, fields:[locator...], has_password:bool, field_count:int}

    Aturan "ada form login":
      - ada field password, ATAU
      - ada tepat satu field teks tunggal (gerbang 1 field) yang BUKAN
        kotak pencarian / langganan newsletter.
    """
    try:
        forms = page.locator("form")
        fcount = forms.count()
    except Exception:
        fcount = 0

    candidates = []

    def _accept(fields, has_pw):
        if has_pw:
            return True
        if len(fields) == 1 and not _is_search_or_news(fields[0]):
            return True
        return False

    # 1) periksa tiap <form>
    for i in range(fcount):
        form = forms.nth(i)
        fields = _fillable_fields(form)
        has_pw = _count_password(form) > 0
        if _accept(fields, has_pw):
            candidates.append({
                "scope": form,
                "fields": fields,
                "has_password": has_pw,
                "field_count": len(fields),
            })

    # 2) kalau tidak ada <form> tapi ada password/input tunggal di halaman
    if not candidates:
        page_fields = _fillable_fields(page)
        has_pw = _count_password(page) > 0
        if _accept(page_fields, has_pw):
            candidates.append({
                "scope": page,
                "fields": page_fields,
                "has_password": has_pw,
                "field_count": len(page_fields),
            })

    if not candidates:
        return None
    # pilih kandidat dengan password lebih dulu, lalu yang field-nya paling sedikit
    candidates.sort(key=lambda c: (not c["has_password"], c["field_count"]))
    return candidates[0]


def _fillable_fields(scope):
    """List locator input yang bisa diisi user (text/email/password/tel/number)
    + textarea, yang terlihat."""
    out = []
    sel = ("input[type=text], input[type=email], input[type=password], "
           "input[type=tel], input[type=number], input:not([type]), textarea")
    try:
        loc = scope.locator(sel)
        n = loc.count()
        for i in range(n):
            el = loc.nth(i)
            try:
                if el.is_visible():
                    out.append(el)
            except Exception:
                pass
    except Exception:
        pass
    return out


def _count_password(scope):
    try:
        return scope.locator(PASSWORD_SELECTOR).count()
    except Exception:
        return 0


def attempt_login(page, form_info, creds):
    """Logic 6/7: isi form, submit, lalu nilai apakah login berhasil.
    - field_count > 1 : isi username + password dari creds
    - field_count == 1: isi PASSWORD saja dari creds (UPDATE-2610; 'alvin' dibuang)
    Kembalikan True bila login dinilai BERHASIL.
    """
    scope = form_info["scope"]
    fields = form_info["fields"]
    url_before = page.url

    # sebagian tema WP punya script yang mengosongkan kolom password ~200ms
    # setelah load (d.value=""). Tunggu dulu agar script itu terlanjur jalan,
    # supaya isian kita tidak ikut terhapus.
    try:
        page.wait_for_timeout(500)
    except Exception:
        pass

    try:
        if form_info["field_count"] == 1:
            pw_only = creds[1] if creds else ""
            fields[0].fill(pw_only, timeout=3000)
        else:
            user, pw = (creds if creds else ("", ""))
            # temukan kolom password (termasuk yang type=text tapi jelas password)
            pw_field = None
            try:
                pwloc = scope.locator(PASSWORD_SELECTOR)
                if pwloc.count() > 0:
                    pw_field = pwloc.first
            except Exception:
                pw_field = None
            # isi username ke field pertama yang BUKAN kolom password
            filled_user = False
            for el in fields:
                is_pw = False
                try:
                    t   = (el.get_attribute("type") or "").lower()
                    ac  = (el.get_attribute("autocomplete") or "").lower()
                    idv = (el.get_attribute("id") or "").lower()
                    nm  = (el.get_attribute("name") or "").lower()
                    is_pw = (t == "password" or ac == "current-password"
                             or "pass" in idv or "pass" in nm or "pwd" in nm)
                except Exception:
                    is_pw = False
                if not is_pw and not filled_user:
                    try:
                        el.fill(user, timeout=3000); filled_user = True
                    except Exception:
                        pass
            # isi password ke kolom password yang terdeteksi (apa pun type-nya)
            if pw_field is not None:
                try:
                    pw_field.fill(pw, timeout=3000)
                except Exception:
                    pass
    except Exception:
        return False

    # submit: utamakan tombol submit yang SEBENARNYA; hindari klik tombol acak
    submitted = False
    for selq in ("button[type=submit]", "input[type=submit]"):
        try:
            btn = scope.locator(selq)
            if btn.count() > 0:
                btn.first.click(timeout=3000)
                submitted = True
                break
        except Exception:
            continue
    # kalau belum: cari <button> yang teksnya seperti tombol login
    if not submitted:
        try:
            btns = scope.locator("button")
            for i in range(min(btns.count(), 10)):
                t = (btns.nth(i).inner_text(timeout=500) or "").lower()
                if any(w in t for w in ("login", "log in", "masuk", "sign in", "submit")):
                    btns.nth(i).click(timeout=3000)
                    submitted = True
                    break
        except Exception:
            pass
    # terakhir: tekan Enter di field terakhir
    if not submitted:
        try:
            fields[-1].press("Enter", timeout=3000)
            submitted = True
        except Exception:
            return False

    # tunggu halaman sesudah submit benar-benar termuat (redirect ke dashboard),
    # berbatas waktu -- lebih andal daripada jeda tetap yang sering kependekan
    try:
        page.wait_for_load_state("networkidle", timeout=8000)
    except Exception:
        pass
    try:
        page.wait_for_timeout(500)   # jeda settle singkat
    except Exception:
        pass

    # ---- (POIN 5) nilai keberhasilan secara lebih KETAT ----
    # Sinyal lama ("URL berpindah ATAU kolom password hilang") terlalu longgar:
    #   - redirect iklan / tambahan query bisa mengubah URL walau login gagal
    #   - sebagian tema menyembunyikan field password via JS walau belum login
    # Maka: ada kata error -> langsung gagal; sukses hanya bila kolom password
    # hilang DAN tidak ada lagi form login tersisa, ATAU PATH URL benar-benar
    # berubah SEKALIGUS kolom password hilang (sekadar query berubah tidak cukup).
    try:
        body = (page.inner_text("body", timeout=3000) or "").lower()
    except Exception:
        body = ""
    if any(w in body for w in LOGIN_ERROR_WORDS):
        return False

    path_before = urlsplit(url_before).path
    try:
        path_after = urlsplit(page.url).path
    except Exception:
        path_after = path_before
    path_changed = (path_after != path_before)
    still_has_pw = _count_password(page) > 0
    still_login_form = find_login_form(page) is not None

    if not still_has_pw and not still_login_form:
        return True
    if path_changed and not still_has_pw:
        return True
    return False


# ==========================================================================
# ==================  PENELUSURAN SATU LINK (logic 1-7)  ==================
# ==========================================================================
def process_link(context, entry, log=print):
    """Telusuri satu link input dari awal sampai dapat label akhir.

    (UPDATE-2410) Mengembalikan (label, url_tempat_ketemu). url_tempat_ketemu
    hanya berisi nilai untuk L_PANEL (URL hasil potong path tempat panel benar-
    benar ditemukan); untuk label lain = None."""
    original = entry["url"]
    creds = entry["creds"]
    from_auth = entry["from_auth"]

    current = normalize_url(original)
    saw_displayed = False
    saw_login_failure = False
    login_tried = set()   # pengaman: 1 URL hanya dicoba login sekali
    visited_steps = 0
    start_t = time.monotonic()

    page = context.new_page()
    page.set_default_timeout(NAV_TIMEOUT_MS)
    page.set_default_navigation_timeout(NAV_TIMEOUT_MS)
    # auto-tutup dialog JS (alert/confirm/beforeunload) supaya tidak menggantung
    try:
        page.on("dialog", lambda d: d.dismiss())
    except Exception:
        pass

    try:
        while visited_steps < MAX_STEPS_PER_LINK:
            visited_steps += 1

            # pengaman: batas waktu total per link (memicu sebelum batas keras)
            if time.monotonic() - start_t > PER_LINK_BUDGET_SEC:
                log("      -> melewati batas waktu per link, ditandai gagal koneksi")
                return L_CONN, None

            log(f"      -> buka: {current}")

            # ---- Logic 1 ----
            ok, status, text = open_page(page, current)
            if not ok:
                # GAGAL KONEKSI (bukan blank): JANGAN naik path -- langsung
                # tandai perlu diulang. Ini mencegah macet menunggu timeout
                # beruntun saat internet putus.
                log("      -> gagal koneksi/timeout saat membuka")
                return L_CONN, None

            # (UPDATE-16112026) GERBANG 2xx: hanya status 200-299 yang dianalisis.
            # 3xx tujuan-akhir aneh, 4xx, 5xx, dan status 0 (tak terbaca) -> bukan
            # panel -> naik path. Ini menutup celah lama saat status=0 lolos ke
            # deteksi, sekaligus menegaskan: cuma halaman "OK" yang dinilai panel.
            if not (200 <= status <= 299):
                log(f"      -> HTTP {status} (bukan 2xx), dilewati -> naik path")
                up = parent_url(current)
                if up is None:
                    break
                current = normalize_url(up)
                continue

            # (UPDATE-16112026) SOFT-ERROR: status 200 tapi ISI-nya halaman error
            # (500/502/503/403/404/suspended/db-error). Server nakal kirim 200.
            low404 = text.lower()
            if any(k in low404 for k in SOFT_ERROR_PHRASES):
                log("      -> indikasi halaman error (soft, status 200), dilewati -> naik path")
                up = parent_url(current)
                if up is None:
                    break
                current = normalize_url(up)
                continue

            if is_blank(page, ok, status, text):
                # halaman blank (terjangkau tapi kosong) -> Logic 3 (naik path)
                up = parent_url(current)
                if up is None:
                    break               # path habis -> selesai
                current = normalize_url(up)
                continue

            saw_displayed = True

            # ---- "Index of" (listing direktori) -> skip SEBELUM cek panel ----
            # Halaman 'Index of /' penuh nama folder/file yang bisa memicu skor
            # panel secara keliru (public_html, admin, dll). Maka cek ini HARUS
            # dilakukan lebih dulu: kalau Index of, langsung dilewati, bukan panel.
            if is_index_of(page, text):
                log("      -> halaman 'Index of' (listing direktori), dilewati")
                up = parent_url(current)
                if up is None:
                    break               # path habis -> selesai (bukan panel)
                current = normalize_url(up)
                continue

            # ---- WordPress admin (wp-admin) -> langsung PANEL ----
            if is_wp_admin(page, text):
                log("      -> WordPress admin (wp-admin) -> PANEL")
                return L_PANEL, current

            # ---- Logic 2 ----
            panel, score, hits = detect_panel(page, text)
            if panel:
                log(f"      -> PANEL (skor {score}: {', '.join(hits)})")
                return L_PANEL, current
            log(f"      -> bukan panel (skor {score}: {', '.join(hits)})")

            # ---- Logic 4 ----
            form = find_login_form(page)
            if form is None:
                # tidak ada form login -> Logic 3 (naik path)
                up = parent_url(current)
                if up is None:
                    break
                current = normalize_url(up)
                continue

            # ---- Logic 5 ----
            fc = form["field_count"]
            if fc > 1:
                # butuh kredensial
                if from_auth and creds:
                    if current in login_tried:
                        # sudah pernah dicoba login di URL ini -> jangan ulang
                        saw_login_failure = True
                        up = parent_url(current)
                        if up is None:
                            break
                        current = normalize_url(up)
                        continue
                    login_tried.add(current)
                    log(f"      -> form {fc} field, coba login (kredensial)")
                    if attempt_login(page, form, creds):
                        log("      -> login BERHASIL, ulang dari Logic 1")
                        current = normalize_url(page.url)
                        continue                      # Logic 6: sukses -> Logic 1
                    else:
                        log("      -> login GAGAL")
                        saw_login_failure = True      # Logic 6: gagal -> Logic 3
                        up = parent_url(current)
                        if up is None:
                            break
                        current = normalize_url(up)
                        continue
                else:
                    # File tanpa kredensial & form >1 field:
                    # jangan coba login, tandai gagal login, tetap naik path
                    log(f"      -> form {fc} field tanpa kredensial, tandai tidak bisa login")
                    saw_login_failure = True
                    up = parent_url(current)
                    if up is None:
                        break
                    current = normalize_url(up)
                    continue
            else:
                # field == 1 -> isi PASSWORD dari file (Logic 7, UPDATE-2610)
                if current in login_tried:
                    saw_login_failure = True
                    up = parent_url(current)
                    if up is None:
                        break
                    current = normalize_url(up)
                    continue
                login_tried.add(current)
                if not (from_auth and creds and creds[1]):
                    # form 1 field tapi tidak ada password untuk link ini
                    log("      -> form 1 field tanpa password, tandai tidak bisa login")
                    saw_login_failure = True
                    up = parent_url(current)
                    if up is None:
                        break
                    current = normalize_url(up)
                    continue
                log("      -> form 1 field, isi password dari file")
                if attempt_login(page, form, creds):
                    log("      -> berhasil masuk, ulang dari Logic 1")
                    current = normalize_url(page.url)
                    continue                          # Logic 7: sukses -> Logic 1
                else:
                    log("      -> gagal masuk")
                    saw_login_failure = True          # Logic 7: gagal -> Logic 3
                    up = parent_url(current)
                    if up is None:
                        break
                    current = normalize_url(up)
                    continue

        # ---- penelusuran selesai: tentukan label berdasar prioritas ----
        if saw_login_failure:
            return L_NOLOGIN, None
        if saw_displayed:
            return L_NOPANEL, None
        return L_BLANK, None
    finally:
        try:
            page.close()
        except Exception:
            pass


# ==========================================================================
# ==============================  LAPORAN  =================================
# ==========================================================================
def load_existing_report(out_dir):
    """Baca report.txt lama -> (labels{url:label}, creds{url:(user,pass)},
    found{url:url_panel}).

    (UPDATE-2410) Bagian 'page is panel' kini berformat berlabel:
        asli - <url input>
        panel - <url tempat panel ditemukan>   (opsional, bila beda dari asli)
        user - <username>                       (opsional)
        pass - <password>                       (opsional)
    Parser ini TETAP memahami format LAMA (3 baris polos: url/user/pass), supaya
    report.txt hasil run sebelumnya tidak hilang saat diakumulasi."""
    labels = {}
    creds = {}
    found = {}
    path = os.path.join(out_dir, REPORT_FILE)
    if not os.path.exists(path):
        return labels, creds, found
    valid = set(REPORT_ORDER)
    current = None
    panel_block = []

    def flush_panel():
        if not panel_block:
            return
        url = f_url = u = p = None
        plain = []   # baris tanpa label (format lama)
        for ln in panel_block:
            if ln.startswith("asli - "):
                url = ln.split(" - ", 1)[1].strip()
            elif ln.startswith("panel - "):
                f_url = ln.split(" - ", 1)[1].strip()
            elif ln.startswith("user - "):
                u = ln.split(" - ", 1)[1].strip()
            elif ln.startswith("pass - "):
                p = ln.split(" - ", 1)[1].strip()
            else:
                plain.append(ln)
        # fallback format lama: plain = [url, user, pass]
        if url is None and plain:
            url = plain[0]
            if len(plain) >= 3:
                u, p = plain[1], plain[2]
        if url:
            labels[url] = L_PANEL
            # (UPDATE-2610) password-saja: u tidak ada -> simpan ("", p)
            if p is not None:
                creds[url] = (u or "", p)
            if f_url:
                found[url] = f_url
        panel_block.clear()

    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            st = raw.strip()
            m = re.match(r"^=== (.*) \(\d+\) ===$", st)
            if m:
                flush_panel()
                lbl = m.group(1)
                current = lbl if lbl in valid else None
                continue
            if current == L_PANEL:
                if st == "":
                    flush_panel()
                else:
                    panel_block.append(st)
                continue
            if st and current:
                labels[st] = current
    flush_panel()
    return labels, creds, found


def _atomic_write(path, text):
    """(POIN 11) Tulis file secara atomik: tulis ke file sementara lalu
    os.replace(). Kalau program dihentikan (Ctrl+C) di tengah penulisan,
    report.txt lama tetap utuh -- tidak pernah setengah tertulis / korup.

    (UPDATE-2410) Di Windows os.replace bisa ditolak sesaat (WinError 5) saat
    file tujuan dipegang antivirus/indexer/editor. Maka dicoba beberapa kali;
    kalau tetap gagal, tulis langsung sebagai cadangan supaya program tidak mati."""
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        try:
            os.fsync(f.fileno())
        except Exception:
            pass
    # coba rename atomik beberapa kali (atasi lock sesaat dari AV/indexer)
    for _ in range(5):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.3)
    # cadangan: tulis langsung ke file tujuan (kurang atomik, tapi tak crash)
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        try:
            os.remove(tmp)
        except Exception:
            pass
    except PermissionError:
        print(f"      -> GAGAL menulis {os.path.basename(path)} "
              f"(sedang dibuka/dikunci?). Dilewati, tersimpan saat tulis berikutnya.")


def _panel_entry_lines(u, cm, fm):
    """(UPDATE-2410) Bangun baris-baris satu entri panel berformat berlabel:
        asli - <url input>
        panel - <url tempat panel ditemukan>   (hanya bila beda dari asli)
        user - <username>                       (bila ada)
        pass - <password>                       (bila ada)
    """
    out = [f"asli - {u}\n"]
    f_url = fm.get(u)
    if f_url and f_url != u:
        out.append(f"panel - {f_url}\n")
    c = cm.get(u)
    if c:
        if c[0]:                                  # (UPDATE-2610) user kosong -> tidak ditulis
            out.append(f"user - {c[0]}\n")
        out.append(f"pass - {c[1] or ''}\n")
    out.append("\n")   # pemisah antar entri panel
    return out


def write_report(results, out_dir, creds_map=None, found_map=None):
    """results: list of (url, label). creds_map: {url:(user,pass)}.
    found_map: {url: url_tempat_panel_ditemukan} untuk entri panel."""
    cm = creds_map or {}
    fm = found_map or {}
    buckets = {lab: [] for lab in REPORT_ORDER}
    for url, label in results:
        buckets.setdefault(label, []).append(url)

    if SEPARATE_FILES:
        name_map = {
            L_PANEL:   "hasil-panel.txt",
            L_NOPANEL: "hasil-bukan-panel.txt",
            L_NOLOGIN: "hasil-tidak-bisa-login.txt",
            L_BLANK:   "hasil-blank-error.txt",
            L_CONN:    "hasil-gagal-koneksi.txt",
        }
        for label, fname in name_map.items():
            parts = []
            for u in buckets.get(label, []):
                if label == L_PANEL:
                    parts += _panel_entry_lines(u, cm, fm)
                else:
                    parts.append(u + "\n")
            _atomic_write(os.path.join(out_dir, fname), "".join(parts))
        return list(name_map.values())
    else:
        lines = []
        for label in REPORT_ORDER:
            lines.append(f"=== {label} ({len(buckets[label])}) ===\n")
            if label == L_PANEL:
                for u in buckets[label]:
                    lines += _panel_entry_lines(u, cm, fm)
            else:
                for u in buckets[label]:
                    lines.append(u + "\n")
                lines.append("\n")
        _atomic_write(os.path.join(out_dir, REPORT_FILE), "".join(lines))
        return [REPORT_FILE]


# ==========================================================================
# ==============================  SELF TEST  ==============================
# ==========================================================================
def self_test():
    """Uji parser, normalisasi, dan naik-path tanpa membuka browser."""
    print("== SELF TEST ==")
    # normalisasi
    assert normalize_url("situs.com/a/") == "https://situs.com/a"
    assert normalize_url("https://Situs.com/A") == "https://situs.com/A"
    assert normalize_url("https://x.com/") == "https://x.com"
    # naik path (domain telanjang TIDAK dicek)
    assert parent_url("https://s.com/a/b/c") == "https://s.com/a/b"
    assert parent_url("https://s.com/a/b") == "https://s.com/a"
    assert parent_url("https://s.com/a") is None   # berhenti di path terakhir
    assert parent_url("https://s.com") is None
    # contoh dari pengguna: domain.com/indonesia/index.php -> /indonesia -> stop
    assert parent_url("https://domain.com/indonesia/index.php") == "https://domain.com/indonesia"
    assert parent_url("https://domain.com/indonesia") is None

    # (POIN 3) parsing auth -- format BARIS TUNGGAL dengan pemisah ':'
    sample = os.path.join(tempfile.gettempdir(), "_pc_auth_sample.txt")
    with open(sample, "w", encoding="utf-8") as f:
        f.write("https://panel1.com/x:user1:pass1\n"
                "https://panel2.com/y:user2:pass2\n"
                "https://panel3.com/z\n")  # entri tanpa kredensial
    e = parse_auth_file(sample)
    assert len(e) == 3, e
    assert e[0]["creds"] == ("user1", "pass1"), e[0]
    assert e[1]["creds"] == ("user2", "pass2"), e[1]
    assert e[2]["creds"] is None, e[2]
    os.remove(sample)

    # URL dengan port tidak boleh rusak oleh pemisah ':' (rsplit dari kanan)
    sample2 = os.path.join(tempfile.gettempdir(), "_pc_auth_sample2.txt")
    with open(sample2, "w", encoding="utf-8") as f:
        f.write("https://host.com:8080/panel:admin:secret\n")
    e2 = parse_auth_file(sample2)
    assert e2[0]["url"] == "https://host.com:8080/panel", e2[0]
    assert e2[0]["creds"] == ("admin", "secret"), e2[0]
    os.remove(sample2)

    # (UPDATE-2610) password saja: url---password (password boleh memuat ':')
    sample3 = os.path.join(tempfile.gettempdir(), "_pc_auth_sample3.txt")
    with open(sample3, "w", encoding="utf-8") as f:
        f.write("https://pw.com/panel---rahasia\n"
                "https://pw2.com/x---pa:ss\n"
                "https://2field.com/x:admin:pw\n")
    e3 = parse_auth_file(sample3)
    os.remove(sample3)
    assert e3[0]["url"] == "https://pw.com/panel" and e3[0]["creds"] == ("", "rahasia"), e3[0]
    assert e3[1]["creds"] == ("", "pa:ss"), e3[1]
    assert e3[2]["creds"] == ("admin", "pw"), e3[2]

    # (UPDATE-15112026) dedup SQLite: migrasi dari txt, contains, add, reset
    dbp = os.path.join(tempfile.gettempdir(), "_pc_dedup_test.db")
    txtp = os.path.join(tempfile.gettempdir(), "_pc_dedup_old.txt")
    for p in (dbp, txtp):
        if os.path.exists(p):
            os.remove(p)
    with open(txtp, "w", encoding="utf-8") as f:
        f.write("https://a.com/x\n""https://b.com/y\tgagal-koneksi\n")
    cx = open_dedup(dbp)
    assert migrate_txt_to_db(cx, txtp) == 2
    assert dedup_count(cx) == 2
    assert dedup_contains(cx, normalize_url("https://a.com/x"))
    assert not dedup_contains(cx, normalize_url("https://c.com/z"))
    dedup_add(cx, normalize_url("https://c.com/z"))
    assert dedup_contains(cx, normalize_url("https://c.com/z"))
    assert migrate_txt_to_db(cx, txtp) == 0   # tidak impor ulang bila sudah terisi
    dedup_reset(cx)
    assert dedup_count(cx) == 0
    cx.close()
    os.remove(dbp); os.remove(txtp)

    # (UPDATE-16112026) penanda file-manager: regex izin, aksi URL, dir, soft-error
    assert PERM_RE.search("drwxr-xr-x  2 root root 4096 Nov 16 index.php")
    assert PERM_RE.search("total 12\n-rw-r--r-- 1 www-data www-data 220 .bashrc")
    assert not PERM_RE.search("undergrowth drwxyz tanpa pola valid")  # bukan izin
    assert _FILE_ACTION_RE.search("/fm/?act=delete&file=x.php")
    assert _FILE_ACTION_RE.search("index.php?action=upload")
    assert not _FILE_ACTION_RE.search("?action=edit")        # 'edit' bukan aksi file
    assert not _FILE_ACTION_RE.search("?p=2")                # pagination
    assert _DIR_PARAM_RE.search("explorer.php?dir=/home/user")
    assert _DIR_PARAM_RE.search("?path=public_html")
    assert not _DIR_PARAM_RE.search("?p=123")                # permalink WP, bukan dir
    assert any(k in "500 internal server error".lower() for k in SOFT_ERROR_PHRASES)
    assert any(k in "this account has been suspended" for k in SOFT_ERROR_PHRASES)
    assert not any(k in "selamat datang di panel anda" for k in SOFT_ERROR_PHRASES)

    print("  normalisasi URL .......... OK")
    print("  naik path (parent_url) ... OK")
    print("  parsing file auth ........ OK")
    print("  password-saja (---) ...... OK")
    print("  dedup SQLite ............. OK")
    print("  penanda file-manager ..... OK")
    print("== SEMUA LULUS ==")


# ==========================================================================
# ============  PROSES PEKERJA + TIMEOUT KERAS (anti-stuck)  ===============
# ==========================================================================
# Seluruh kerja Playwright dijalankan di PROSES terpisah yang terus hidup.
# Parent mengirim 1 link, lalu menunggu hasilnya dengan batas waktu keras.
# Kalau pekerja tidak menjawab dalam batas itu (membeku), parent membunuh
# paksa proses pekerja dan menghidupkannya kembali (browser dibuka ulang).

def _worker_loop(in_q, out_q):
    """Berjalan di proses anak: buka browser sekali, proses link dari antrean."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        out_q.put("__NO_PLAYWRIGHT__")
        return
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)

        def _new_ctx():
            return browser.new_context(ignore_https_errors=IGNORE_HTTPS_ERRORS,
                                       accept_downloads=False)

        context = _new_ctx()
        done = 0
        while True:
            try:
                task = in_q.get()
            except Exception:
                break
            if task is None:        # sinyal berhenti
                break
            try:
                result = process_link(context, task)   # (label, url_ketemu)
            except Exception as ex:
                print(f"      -> error tak terduga di worker: {ex}")
                result = (L_BLANK, None)
            out_q.put(result)

            # (POIN 10) daur-ulang context tiap RECYCLE_EVERY link -> bebaskan
            # memori Chromium yang menumpuk pada loop panjang.
            done += 1
            if RECYCLE_EVERY and done % RECYCLE_EVERY == 0:
                try:
                    context.close()
                except Exception:
                    pass
                try:
                    context = _new_ctx()
                except Exception:
                    break
        try:
            browser.close()
        except Exception:
            pass


class Worker:
    """1 proses pekerja non-blokir: bisa dicek hasilnya tanpa menunggu."""
    def __init__(self):
        self.p = None
        self.in_q = None
        self.out_q = None
        self.task = None        # entry yang sedang diproses (None = nganggur)
        self.started = 0.0
        self.last_label = None  # label terakhir yang dihasilkan pekerja ini
        self.start()

    def start(self):
        self.in_q = mp.Queue()
        self.out_q = mp.Queue()
        self.p = mp.Process(target=_worker_loop, args=(self.in_q, self.out_q),
                            daemon=True)
        self.p.start()

    def submit(self, entry):
        self.task = entry
        self.started = time.monotonic()
        self.in_q.put(entry)

    def poll(self):
        """Ambil hasil kalau sudah ada, else None (tidak menunggu)."""
        try:
            return self.out_q.get_nowait()
        except queue.Empty:
            return None

    def busy(self):
        return self.task is not None

    def expired(self, hard):
        return self.busy() and (time.monotonic() - self.started > hard)

    def dead(self):
        """(POIN 7) True bila pekerja sedang memegang tugas tapi prosesnya sudah
        mati tak terduga (CRASH) -- dibedakan dari sekadar membeku (expired)."""
        return self.busy() and (self.p is None or not self.p.is_alive())

    def stop(self):
        try:
            if self.p and self.p.is_alive():
                self.p.terminate()
                self.p.join(timeout=5)
        except Exception:
            pass
        self.p = None

    def recycle(self):
        self.stop()
        self.start()
        self.task = None

# ==========================================================================
# ================================  MAIN  =================================
# ==========================================================================
def main():
    ap = argparse.ArgumentParser(description="Panel Checker (Python + Playwright)")
    ap.add_argument("--links", help="file txt berisi link saja (tanpa kredensial)")
    ap.add_argument("--auth",  help="file txt berisi link + ':user:pass'")
    ap.add_argument("--out", default=".", help="folder output (default: folder ini)")
    ap.add_argument("--self-test", action="store_true", help="uji parser tanpa browser")
    ap.add_argument("--reset-dedup", action="store_true", help="kosongkan database dedup (dedup.db)")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return

    # (UPDATE-15112026) dedup pakai SQLite (dedup.db)
    db_path = os.path.join(args.out, DEDUP_DB)
    conn = open_dedup(db_path)

    if args.reset_dedup:
        dedup_reset(conn)
        conn.close()
        print(f"[i] {db_path} dikosongkan.")
        return

    # migrasi sekali dari sudah-dicek.txt lama (bila dedup.db masih kosong)
    migrated = migrate_txt_to_db(conn, os.path.join(args.out, DEDUP_FILE))
    if migrated:
        print(f"[i] Migrasi: {migrated} link dari {DEDUP_FILE} diimpor ke {DEDUP_DB} "
              f"(file teks dibiarkan sebagai cadangan).")

    if not args.links and not args.auth:
        conn.close()
        ap.error("beri minimal satu input: --links dan/atau --auth")

    # kumpulkan entri
    entries = []
    if args.links:
        entries += parse_links_file(args.links)
    if args.auth:
        entries += parse_auth_file(args.auth)

    if not entries:
        print("[!] Tidak ada link untuk diproses.")
        conn.close()
        return

    # dedup: cek per-URL ke database (tak perlu memuat semua ke memori).
    # seen_run = penjaga duplikat DALAM satu run ini saja (kecil).
    seen_run = set()
    to_process = []
    skipped = 0
    for e in entries:
        n = normalize_url(e["url"])
        if not n:
            continue                  # baris tak bisa diurai -> lewati
        if n in seen_run or dedup_contains(conn, n):
            skipped += 1
            continue
        e["_norm"] = n
        to_process.append(e)
        seen_run.add(n)  # hindari duplikat dalam satu run

    print(f"[i] Total entri: {len(entries)} | sudah pernah dicek (dilewati): {skipped} "
          f"| akan diproses: {len(to_process)}")
    if not to_process:
        print("[i] Tidak ada link baru. Selesai.")
        conn.close()
        return

    # cek Playwright terpasang (import cepat; kerja sebenarnya di proses pekerja)
    try:
        import playwright  # noqa: F401
    except ImportError:
        print("[!] Playwright belum terpasang. Jalankan:")
        print("    pip install playwright")
        print("    playwright install chromium")
        sys.exit(1)

    report_map, creds_map, found_map = load_existing_report(args.out)   # akumulasi lintas run
    results = []
    consecutive_conn = 0      # hitung gagal koneksi BERUNTUN (urutan selesai)
    stopped_offline = False
    interrupted = False
    remaining = 0
    processed = 0

    total = len(to_process)
    next_idx = 0
    stop_assign = False

    workers = [Worker() for _ in range(max(1, PARALLEL_WORKERS))]

    def record_result(entry, label, found_url=None):
        nonlocal processed, consecutive_conn, stop_assign, remaining, stopped_offline
        processed += 1
        print(f"[{processed}/{total}] {entry['url']}  => {label}")
        results.append((entry["url"], label))
        report_map[entry["url"]] = label
        if entry.get("creds"):
            creds_map[entry["url"]] = entry["creds"]
        # (UPDATE-2410) simpan URL tempat panel ditemukan (bila beda dari asli)
        if label == L_PANEL and found_url and found_url != entry["url"]:
            found_map[entry["url"]] = found_url

        if label == L_CONN:
            consecutive_conn += 1
        else:
            consecutive_conn = 0

        if label == L_CONN:
            should_record = RECORD_CONN_IN_DEDUP
        else:
            should_record = (label != L_BLANK) or RECORD_BLANK_IN_DEDUP
        if should_record:
            dedup_add(conn, entry["_norm"],
                "gagal-koneksi" if label == L_CONN else None)

        if processed % 5 == 0:     # tulis laporan tiap 5 link (hemat I/O)
            write_report(list(report_map.items()), args.out, creds_map, found_map)

        # (POIN 8) Sinyal "internet putus" dibuat lebih kuat untuk mode paralel.
        # Selain sekian hasil L_CONN beruntun (menurut urutan SELESAI), kita juga
        # pastikan SEMUA pekerja yang sudah menghasilkan apa pun kini label
        # terakhirnya juga L_CONN. Ini mencegah berhenti dini hanya karena satu
        # pekerja kebetulan gagal berurutan sementara pekerja lain masih sukses.
        if consecutive_conn >= CONSECUTIVE_CONN_LIMIT and not stop_assign:
            seen_labels = [w.last_label for w in workers if w.last_label is not None]
            all_conn = bool(seen_labels) and all(l == L_CONN for l in seen_labels)
            if all_conn:
                stop_assign = True
                stopped_offline = True
                remaining = total - processed
                print(f"\n[!] {consecutive_conn} link beruntun gagal koneksi & semua "
                      f"pekerja gagal — internet kemungkinan terputus. "
                      f"Berhenti membagikan link baru.")

    try:
        # bagikan link awal ke tiap pekerja
        for w in workers:
            if next_idx < total and not stop_assign:
                w.submit(to_process[next_idx]); next_idx += 1

        while any(w.busy() for w in workers):
            progressed = False
            for w in workers:
                if not w.busy():
                    continue
                res = w.poll()
                if res == "__NO_PLAYWRIGHT__":
                    raise RuntimeError("playwright_missing")
                if res is not None:
                    label, found_url = res      # (UPDATE-2410) worker kirim tuple
                    entry = w.task; w.task = None
                    w.last_label = label
                    record_result(entry, label, found_url)
                    progressed = True
                    if next_idx < total and not stop_assign:
                        w.submit(to_process[next_idx]); next_idx += 1
                elif w.dead():
                    # (POIN 7) pekerja CRASH (bukan membeku, bukan gagal koneksi).
                    # Coba ulang sekali; kalau crash lagi tandai blank/error --
                    # BUKAN L_CONN, supaya tidak tertukar dengan internet putus.
                    entry = w.task
                    w.recycle()
                    if entry.get("_crash_retry", 0) < 1:
                        entry["_crash_retry"] = entry.get("_crash_retry", 0) + 1
                        print("      -> pekerja crash tak terduga, dicoba ulang sekali")
                        w.submit(entry)
                    else:
                        print("      -> pekerja crash lagi, ditandai blank/error")
                        w.last_label = L_BLANK
                        record_result(entry, L_BLANK)
                        if next_idx < total and not stop_assign:
                            w.submit(to_process[next_idx]); next_idx += 1
                    progressed = True
                elif w.expired(HARD_LINK_TIMEOUT_SEC):
                    entry = w.task
                    print(f"      -> melewati batas keras ({HARD_LINK_TIMEOUT_SEC}s), "
                          f"proses dimatikan paksa")
                    w.recycle()
                    w.last_label = L_CONN
                    record_result(entry, L_CONN)
                    progressed = True
                    if next_idx < total and not stop_assign:
                        w.submit(to_process[next_idx]); next_idx += 1
            if not progressed:
                time.sleep(0.2)     # tidak ada yang selesai -> jeda singkat
    except RuntimeError:
        print("[!] Playwright belum terpasang. Jalankan:")
        print("    pip install playwright")
        print("    playwright install chromium")
        for w in workers:
            w.stop()
        sys.exit(1)
    except KeyboardInterrupt:
        interrupted = True
        remaining = total - processed
        print(f"\n[!] Dihentikan manual (Ctrl+C). Hasil {processed} link yang sudah "
              f"dicek tetap disimpan.")
    finally:
        for w in workers:
            w.stop()
        try:
            conn.close()
        except Exception:
            pass

    # laporan final (pastikan versi terbaru tersimpan)
    files = write_report(list(report_map.items()), args.out, creds_map, found_map)

    # ringkasan
    counts = {lab: 0 for lab in REPORT_ORDER}
    for _, label in results:
        counts[label] = counts.get(label, 0) + 1
    print("\n==================== RINGKASAN ====================")
    for label in REPORT_ORDER:
        print(f"  {label:34s}: {counts[label]}")
    print(f"  {'TOTAL diproses':34s}: {len(results)}")
    print(f"  Laporan ditulis ke: {', '.join(files)}")
    if stopped_offline:
        print(f"\n  [!] DIHENTIKAN karena koneksi terputus.")
        print(f"      {remaining} link belum sempat dicek.")
        print(f"      Link 'gagal koneksi' & yang belum dicek TIDAK dicatat ke "
              f"{DEDUP_DB},")
        print(f"      jadi tinggal jalankan ulang tool ini setelah internet kembali.")
    elif interrupted:
        print(f"\n  [!] DIHENTIKAN manual (Ctrl+C).")
        print(f"      {remaining} link belum sempat dicek; hasilnya ada di laporan.")
        print(f"      Link yang belum dicek TIDAK dicatat ke {DEDUP_DB},")
        print(f"      jadi tinggal jalankan ulang untuk melanjutkan.")
    print("===================================================")


if __name__ == "__main__":
    mp.freeze_support()   # aman untuk Windows (spawn)
    main()