# core/browser.py
from playwright.sync_api import sync_playwright
import time

def solve_js_wall(login_url: str, username: str, password: str) -> dict:
    print("      [*] Membuka browser untuk menembus JS Wall...")
    cookies = {}
    user_agent = ""
    posts = [] # C-2: Rekam request POST
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        
        page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        page.on("dialog", lambda dialog: dialog.accept())
        
        # C-2: Rekam aktivitas POST
        page.on("request", lambda r: posts.append(r) if r.method == "POST" else None)
        
        status = "unknown"
        
        try:
            page.goto(login_url, timeout=30000)
            page.wait_for_load_state("networkidle", timeout=10000)
            
            user_input = page.locator("input[type='text'], input[type='email'], input[name*='user'], input[name*='email']").first
            pass_input = page.locator("input[type='password']").first
            submit_btn = page.locator("button[type='submit'], input[type='submit'], button:has-text('Login')").first
            
            if user_input.is_visible() and pass_input.is_visible():
                user_input.fill(username)
                pass_input.fill(password)
                
                # Matikan HTML5 Validation
                page.evaluate("() => document.querySelectorAll('form').forEach(f => f.setAttribute('novalidate', ''))")
                
                submit_btn.click()
                page.wait_for_timeout(4000) # Tunggu AJAX
                
                if not posts:
                    print("      [!] Tidak ada request POST yang terkirim. Diblokir HTML5/JS?")
                    status = "validation-blocked"
                elif page.locator("input[type='password']").count() > 0:
                    print("      [!] Form login masih ada setelah POST.")
                    status = "still-login"
                else:
                    print("      [v] Login via browser selesai. Mengambil cookies...")
                    status = "ok"
            else:
                print("      [!] Tidak menemukan form login di halaman browser.")
                status = "no-form"
            
            for c in context.cookies():
                cookies[c["name"]] = c["value"]
                
            user_agent = page.evaluate("navigator.userAgent")
            
        except Exception as e:
            print(f"      [!] Browser Error: {e}")
            status = "error"
        finally:
            final_url = page.url if page else login_url
            browser.close()
            
    return {"cookies": cookies, "user_agent": user_agent, "status": status, "final_url": final_url}