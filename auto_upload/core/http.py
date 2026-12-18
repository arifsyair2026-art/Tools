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


MAX_REQUESTS_PER_STAGE = {3: 40, 4: 120, 5: 30, 7: 80, 9: 70}

def stage_budget_ok(ctx, stage_no, used):
    cap = MAX_REQUESTS_PER_STAGE.get(stage_no, 50)
    return used < cap and not ctx.aborted and ctx.blocked_streak < 2