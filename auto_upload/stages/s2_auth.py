# stages/s2_auth.py
from selectolax.lexbor import LexborHTMLParser as HTMLParser
from core.stage import BaseStage
from core.context import ScanContext
from core.http import get_advanced_client # Import ini buat update client klo pake browser

class S2Auth(BaseStage):
    @property
    def name(self) -> str: return "Tahap 2 - Akses Login"

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Mencoba login ke {ctx.target.login_url}...")
        
        # Simpan cookie sebelum login (buat pembanding)
        pre_login_cookies = dict(ctx.client.cookies)

        res = ctx.client.get(ctx.target.login_url)
        tree = HTMLParser(res.text)
        payload = {}
        
        # Ambil SEMUA hidden input (termasuk CSRF)
        for node in tree.css("input[type='hidden']"):
            name = node.attributes.get("name")
            if name:
                payload[name] = node.attributes.get("value", "")

        username_field = "username"
        password_field = "password"
        
        user_node = tree.css_first("input[type='text'], input[type='email'], input[name='username']")
        pass_node = tree.css_first("input[type='password']")
        
        if user_node: username_field = user_node.attributes.get("name", "username")
        if pass_node: password_field = pass_node.attributes.get("name", "password")

        payload[username_field] = ctx.target.username
        payload[password_field] = ctx.target.password

        # --- LOG DEBUGGING (P1-9: Mask password) ---
        masked_payload = {k: "***" if k == password_field else v for k, v in payload.items()}
        print(f"      [DEBUG] Mengirim data: {masked_payload}")

        # 4. Tembak POST login
        try:
            res = ctx.client.post(ctx.target.login_url, data=payload)
            
            # P1-8: Deteksi Sukses tanpa hardcode bahasa Inggris
            post_login_cookies = dict(ctx.client.cookies)
            cookie_changed = post_login_cookies != pre_login_cookies
            redirect_internal = res.history and len(res.history) > 0 and res.status_code == 200
            
            # Cek apakah form login masih ada di response (kalau hilang, berarti sukses)
            res_tree = HTMLParser(res.text)
            login_form_gone = len(res_tree.css("input[type='password']")) == 0
            
            if cookie_changed or redirect_internal or login_form_gone:
                print("      -> Login BERHASIL! (HTTP Biasa)")
                ctx.is_authenticated = True
                ctx.cookies = post_login_cookies
            else:
                print(f"      [!] Login HTTP gagal. Mencoba tembus pakai Browser (Playwright)...")
                
                # --- FALLBACK KE BROWSER ---
                from core.browser import solve_js_wall
                browser_data = solve_js_wall(ctx.target.login_url, ctx.target.username, ctx.target.password)
                
                if browser_data and browser_data["cookies"]:
                    # P1-7: Pin UA dari browser
                    ctx.client = get_advanced_client(
                        base_url=str(ctx.target.base_url), 
                        custom_headers=ctx.target.headers,
                        user_agent=browser_data["user_agent"]
                    )
                    
                    for k, v in browser_data["cookies"].items():
                        ctx.client.cookies.set(k, v)
                        
                    print("      -> Login BERHASIL! (Bypass Browser - Cookie Didapat)")
                    ctx.is_authenticated = True
                    ctx.cookies = browser_data["cookies"]
                else:
                    print("      [!] Browser juga gagal mendapatkan cookie.")
                    ctx.aborted = True
        except Exception as e:
            print(f"      [!] Error saat login: {e}")
            ctx.aborted = True