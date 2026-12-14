# stages/s2_auth.py
from selectolax.lexbor import LexborHTMLParser as HTMLParser
from core.stage import BaseStage
from core.context import ScanContext
from core.http import get_advanced_client, record_status

class S2Auth(BaseStage):
    @property
    def name(self) -> str: return "Tahap 2 - Akses Login"

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Mencoba login ke {ctx.target.login_url}...")
        
        pre_login_cookies = dict(ctx.client.cookies)
        res = ctx.client.get(ctx.target.login_url)
        record_status(ctx, res.status_code)
        tree = HTMLParser(res.text)
        payload = {}
        
        for node in tree.css("input[type='hidden']"):
            name = node.attributes.get("name")
            if name:
                payload[name] = node.attributes.get("value", "")

        user_node = tree.css_first("input[type='text'], input[type='email'], input[name='username']")
        pass_node = tree.css_first("input[type='password']")
        
        username_field = user_node.attributes.get("name", "username") if user_node else "username"
        password_field = pass_node.attributes.get("name", "password") if pass_node else "password"

        payload[username_field] = ctx.target.username
        payload[password_field] = ctx.target.password

        masked_payload = {k: "***" if k == password_field else v for k, v in payload.items()}
        print(f"      [DEBUG] Mengirim data: {masked_payload}")

        try:
            if getattr(ctx.target, "login_format", "form") == "json":
                res = ctx.client.post(ctx.target.login_url, json=payload)
            else:
                res = ctx.client.post(ctx.target.login_url, data=payload)
            
            record_status(ctx, res.status_code)
            
            # Heuristik Ketat
            res_tree = HTMLParser(res.text)
            login_form_gone = len(res_tree.css("input[type='password']")) == 0
            redirect_internal = res.history and len(res.history) > 0 and res.status_code == 200
            panel_text = res.text.lower()
            has_logout = any(w in panel_text for w in ["logout", "sign out", "keluar", "log-out"])
            
            is_http_success = False
            if redirect_internal and login_form_gone:
                is_http_success = True
            elif login_form_gone and has_logout:
                is_http_success = True

            if is_http_success:
                print("      -> Login BERHASIL! (HTTP Biasa)")
                ctx.is_authenticated = True
                ctx.cookies = dict(ctx.client.cookies)
                # P4-1: Rekam URL panel pasca-login
                ctx.panel_url = str(res.url)
            else:
                print(f"      [!] Login HTTP gagal. Mencoba tembus pakai Browser (Playwright)...")
                
                from core.browser import solve_js_wall
                browser_data = solve_js_wall(ctx.target.login_url, ctx.target.username, ctx.target.password)
                
                # N-7: Hanya status "ok" yang boleh dianggap sukses
                if browser_data.get("status") != "ok":
                     print(f"      [!] Browser gagal login (Status: {browser_data.get('status')}).")
                     ctx.aborted = True
                     return
                
                if browser_data and browser_data["cookies"]:
                    ctx.client = get_advanced_client(
                        base_url=str(ctx.target.base_url), 
                        custom_headers=ctx.target.headers,
                        user_agent=browser_data["user_agent"]
                    )
                    for k, v in browser_data["cookies"].items():
                        ctx.client.cookies.set(k, v)
                        
                    # P4-1: Rekam URL panel pasca-login via Browser
                    final_url = browser_data.get("final_url", "")
                    ctx.panel_url = final_url
                    
                    print(f"      [~] Memverifikasi URL pasca-login: {final_url}")
                    verify_res = ctx.client.get(final_url)
                    verify_tree = HTMLParser(verify_res.text)
                    still_login = len(verify_tree.css("input[type='password']")) > 0
                    
                    if not still_login and verify_res.status_code == 200:
                        print("      -> Login BERHASIL! (Bypass Browser - Verifikasi Sukses)")
                        ctx.is_authenticated = True
                        ctx.cookies = browser_data["cookies"]
                    else:
                        print("      [!] Browser mengembalikan form login. Login gagal.")
                        ctx.aborted = True
                else:
                    print("      [!] Browser juga gagal mendapatkan cookie.")
                    ctx.aborted = True
        except Exception as e:
            print(f"      [!] Error saat login: {e}")
            ctx.aborted = True