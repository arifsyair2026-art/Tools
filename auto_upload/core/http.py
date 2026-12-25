# core/http.py
import os
import random
import ssl
import time
import httpx

def polite_delay(min_sec=0.3, max_sec=1.5):
    """Jeda acak antar request biar nggak diblokir WAF."""
    if os.environ.get("POLITE_DELAY") == "0":
        return
    time.sleep(random.uniform(min_sec, max_sec))

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0"
]

def get_advanced_client(base_url: str, proxy: str = None, custom_headers: dict = None, user_agent: str = None) -> httpx.Client:
    """Membuat HTTP Client yang tahan banting dan kebal SSL."""
    
    # P1-7: Pin UA. Kalau user_agent dikasih, pakai itu. Kalau nggak, pilih acak SATU KALI.
    ua = user_agent if user_agent else random.choice(USER_AGENTS)
    
    headers = {
        "User-Agent": ua,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Connection": "keep-alive"
    }
    
    if custom_headers:
        headers.update(custom_headers)

    # Bypass SSL
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

    transport = httpx.HTTPTransport(retries=3, verify=ssl_context)
    
    client = httpx.Client(
        base_url=base_url,
        headers=headers,
        transport=transport,
        proxy=proxy,
        timeout=20.0,
        follow_redirects=True
    )
    return client

def record_status(ctx, status_code):
    ctx.http_statuses.append(status_code)
    if status_code in (403, 429, 500):
        ctx.blocked_streak += 1
    else:
        ctx.blocked_streak = 0
    
    if ctx.blocked_streak >= 2:
        ctx.verdict = "BLOCKED"
        ctx.aborted = True


# P10-5: cap 9 dinaikkan 70 -> 200 karena sekarang GET pencarian
# (_find_uploaded_url: probe dir buta) ikut dihitung dalam budget.
# P10-6: cap 5 dinaikkan 30 -> 60 karena tiap form kini mengirim 3 probe
# MIME + 1 kontrol .jpg (4 request/form).
MAX_REQUESTS_PER_STAGE = {3: 40, 4: 120, 5: 60, 7: 80, 9: 200}

def stage_budget_ok(ctx, stage_no, used):
    cap = MAX_REQUESTS_PER_STAGE.get(stage_no, 50)
    return used < cap and not ctx.aborted and ctx.blocked_streak < 2


WALL_TITLE_PATTERNS = ("one moment", "just a moment", "attention required")
WALL_BODY_MARKERS = ("wssplashchk", "wsidchk", "cf-chl", "challenge-platform")


def is_wall_response(res) -> bool:
    """Deteksi halaman JS wall / bot-challenge."""
    try:
        body = res.text or ""
    except Exception:
        return False
    low = body.lower()
    if any(p in low for p in WALL_TITLE_PATTERNS):
        return True
    if any(m in low for m in WALL_BODY_MARKERS):
        return True
    if "location.reload" in low and "settimeout" in low and 8000 <= len(body) <= 20000:
        return True
    return False


def response_signature(res) -> dict:
    import hashlib
    body = res.content or b""
    return {
        "status": res.status_code,
        "len": len(body),
        "md5": hashlib.md5(body).hexdigest(),
    }


def matches_baseline(res, baseline: dict) -> bool:
    if not baseline:
        return False
    sig = response_signature(res)
    return (
        sig["status"] == baseline.get("status")
        and sig["len"] == baseline.get("len")
        and sig["md5"] == baseline.get("md5")
    )

class WallAwareClient:
    """Wrapper httpx.Client: deteksi JS wall re-arm dan re-solve maks 2x."""

    MAX_RESOLVE = 2

    def __init__(self, inner, ctx):
        self._inner = inner
        self._ctx = ctx

    def __getattr__(self, item):
        return getattr(self._inner, item)

    def _resolve_count(self) -> int:
        return int(self._ctx.phpinfo.get("wall_resolves", 0))

    def _re_solve(self) -> bool:
        if self._resolve_count() >= self.MAX_RESOLVE:
            return False
        from core.browser import solve_js_wall
        print("      [~] Wall re-arm terdeteksi. Re-solve wall...")
        try:
            data = solve_js_wall(
                str(self._ctx.target.login_url),
                self._ctx.target.username,
                self._ctx.target.password,
            )
        except Exception as e:
            print(f"      [!] Re-solve error: {e}")
            return False
        if not data or data.get("status") != "ok":
            return False
        for k, v in (data.get("cookies") or {}).items():
            self._inner.cookies.set(k, v)
        if data.get("user_agent"):
            self._inner.headers["User-Agent"] = data["user_agent"]
        self._ctx.phpinfo["wall_resolves"] = self._resolve_count() + 1
        print(f"      [v] Re-solve berhasil (#{self._ctx.phpinfo['wall_resolves']})")
        return True

    def request(self, method, url, **kwargs):
        resp = self._inner.request(method, url, **kwargs)
        try:
            if is_wall_response(resp) and getattr(self._ctx, "is_authenticated", False):
                self._ctx.phpinfo["js_wall"] = True
                while is_wall_response(resp) and self._resolve_count() < self.MAX_RESOLVE:
                    if not self._re_solve():
                        break
                    resp = self._inner.request(method, url, **kwargs)
                if is_wall_response(resp):
                    self._ctx.phpinfo["wall_blocked"] = True
                    self._ctx.verdict = "BLOCKED_WALL"
                    self._ctx.aborted = True
        except Exception:
            pass
        return resp

    def get(self, url, **kwargs):
        return self.request("GET", url, **kwargs)

    def post(self, url, **kwargs):
        return self.request("POST", url, **kwargs)


def attach_wall_guard(ctx):
    """Bungkus ctx.client agar wall re-arm ditangani otomatis."""
    try:
        if isinstance(ctx.client, WallAwareClient):
            return ctx.client
        ctx.client = WallAwareClient(ctx.client, ctx)
        return ctx.client
    except Exception:
        return ctx.client