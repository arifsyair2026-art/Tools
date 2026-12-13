# core/browser.py
from playwright.sync_api import sync_playwright
import time

def solve_js_wall(login_url: str, username: str, password: str) -> dict:
    print("      [*] Membuka browser untuk menembus JS Wall...")
    cookies = {}
    user_agent = ""
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        
        page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        page.on("dialog", lambda dialog: dialog.accept())
        
        try:
            page.goto(login_url, timeout=30000)
            page.wait_for_load_state("networkidle", timeout=10000)
            
            user_input = page.locator("input[type='text'], input[type='email'], input[name*='user'], input[name*='email']").first
            pass_input = page.locator("input[type='password']").first
            submit_btn = page.locator("button[type='submit'], input[type='submit'], button:has-text('Login')").first
            
            if user_input.is_visible() and pass_input.is_visible():
                user_input.fill(username)
                pass_input.fill(password)
                
                # P0-4: Matikan validasi HTML5 sebelum ngeklik (biar gak diblokir browser)
                print("      [*] Mematikan validasi HTML5 (novalidate)...")
                page.evaluate("() => document.querySelectorAll('form').forEach(f => f.setAttribute('novalidate', ''))")
                
                submit_btn.click()
                page.wait_for_timeout(3000) # Tunggu AJAX / alert selesai
                print("      [v] Login via browser selesai. Mengambil cookies...")
            else:
                print("      [!] Tidak menemukan form login di halaman browser.")
            
            for c in context.cookies():
                cookies[c["name"]] = c["value"]
                
            user_agent = page.evaluate("navigator.userAgent")
            
        except Exception as e:
            print(f"      [!] Browser Error: {e}")
        finally:
            browser.close()
            
    return {"cookies": cookies, "user_agent": user_agent}