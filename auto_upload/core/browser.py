# core/browser.py
import time
from playwright.sync_api import sync_playwright

UA_DESKTOP = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


def _is_wall_title(title: str) -> bool:
    low = (title or "").lower()
    return "one moment" in low or "just a moment" in low or "attention required" in low


def _wait_for_login_or_wall(page, timeout=45) -> bool:
    """Tunggu sampai wall selesai dan form password muncul."""
    end = time.time() + timeout
    while time.time() < end:
        try:
            title = page.title() or ""
            if not _is_wall_title(title) and page.locator("input[type='password']").count() > 0:
                return True
        except Exception:
            pass
        page.wait_for_timeout(1000)
    return False


def solve_js_wall(login_url: str, username: str, password: str) -> dict:
    print("      [*] Membuka browser untuk menembus JS Wall / login...")
    cookies = {}
    user_agent = UA_DESKTOP
    posts = []
    status = "unknown"
    final_url = login_url

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                f"--user-agent={UA_DESKTOP}",
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--window-size=1400,900",
            ],
        )
        context = browser.new_context(
            user_agent=UA_DESKTOP,
            locale="en-US",
            viewport={"width": 1400, "height": 900},
        )
        page = context.new_page()
        page.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )
        page.on("dialog", lambda dialog: dialog.accept())
        page.on("request", lambda r: posts.append(r) if r.method == "POST" else None)

        try:
            page.goto(login_url, timeout=30000)
            if not _wait_for_login_or_wall(page, timeout=45):
                print("      [!] Wall tidak selesai / form login tidak muncul.")
                status = "wall-blocked"
            else:
                user_input = page.locator(
                    "input[type='text'], input[type='email'], input[name*='user'], input[name*='email']"
                ).first
                pass_input = page.locator("input[type='password']").first
                submit_btn = page.locator(
                    "button[type='submit'], input[type='submit'], button:has-text('Login')"
                ).first

                if user_input.is_visible() and pass_input.is_visible():
                    user_input.fill(username)
                    pass_input.fill(password)
                    page.evaluate(
                        "() => document.querySelectorAll('form').forEach(f => f.setAttribute('novalidate', ''))"
                    )
                    submit_btn.click()
                    page.wait_for_timeout(3000)

                    # kalau wall re-arm / reload, tunggu lagi
                    try:
                        if _is_wall_title(page.title() or ""):
                            _wait_for_login_or_wall(page, timeout=45)
                    except Exception:
                        pass

                    if not posts:
                        print("      [!] Tidak ada POST terkirim (validasi/JS).")
                        status = "validation-blocked"
                    elif page.locator("input[type='password']").count() > 0:
                        print("      [!] Form login masih ada setelah POST.")
                        status = "still-login"
                    else:
                        print("      [v] Login via browser selesai.")
                        status = "ok"
                else:
                    status = "no-form"

            for c in context.cookies():
                cookies[c["name"]] = c["value"]
            user_agent = page.evaluate("navigator.userAgent") or UA_DESKTOP
            final_url = page.url or login_url
        except Exception as e:
            print(f"      [!] Browser Error: {e}")
            status = "error"
        finally:
            try:
                browser.close()
            except Exception:
                pass

    return {
        "cookies": cookies,
        "user_agent": user_agent,
        "status": status,
        "final_url": final_url,
    }