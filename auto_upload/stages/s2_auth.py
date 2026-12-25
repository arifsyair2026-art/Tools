# stages/s2_auth.py
from urllib.parse import urljoin
from selectolax.lexbor import LexborHTMLParser as HTMLParser
from core.stage import BaseStage
from core.context import ScanContext
from core.http import get_advanced_client, record_status, is_wall_response


class S2Auth(BaseStage):
    @property
    def name(self) -> str: return "Tahap 2 - Akses Login"

    def _browser_login(self, ctx: ScanContext) -> None:
        from core.browser import solve_js_wall
        print("      [*] Mencoba login lewat browser (Playwright)...")
        browser_data = solve_js_wall(
            ctx.target.login_url, ctx.target.username, ctx.target.password
        )
        status = (browser_data or {}).get("status", "error")
        if status == "wall-blocked":
            print("      [!] JS wall tidak bisa dilewati browser.")
            ctx.phpinfo["js_wall"] = True
            ctx.verdict = "BLOCKED_WALL"
            ctx.evidence.append("Login gagal: JS wall (browser wall-blocked)")
            ctx.aborted = True
            return
        if status != "ok":
            print(f"      [!] Browser gagal login (status={status}).")
            ctx.verdict = "AUTH_FAILED"
            ctx.evidence.append(f"Login gagal via browser: {status}")
            ctx.aborted = True
            return

        # P10-2: custom_headers yang memuat User-Agent MENIMPA user_agent=
        # (headers.update(custom_headers) di get_advanced_client). Cookie wall
        # terikat UA yang menembusnya -> UA beda = wall balik seketika.
        hdrs = dict(ctx.target.headers or {})
        if browser_data.get("user_agent"):
            hdrs = {k: v for k, v in hdrs.items() if k.lower() != "user-agent"}
        ctx.client = get_advanced_client(
            base_url=str(ctx.target.base_url),
            custom_headers=hdrs,
            user_agent=browser_data.get("user_agent") or None,
        )
        for k, v in (browser_data.get("cookies") or {}).items():
            ctx.client.cookies.set(k, v)
        from core.http import attach_wall_guard
        attach_wall_guard(ctx)

        final_url = browser_data.get("final_url") or ctx.target.login_url
        ctx.panel_url = final_url
        print(f"      [~] Verifikasi URL pasca-login: {final_url}")
        try:
            verify_res = ctx.client.get(final_url)
            if is_wall_response(verify_res):
                ctx.phpinfo["js_wall"] = True
                ctx.verdict = "BLOCKED_WALL"
                ctx.evidence.append("Login gagal: wall muncul lagi setelah browser login")
                ctx.aborted = True
                return
            verify_tree = HTMLParser(verify_res.text)
            still_login = len(verify_tree.css("input[type='password']")) > 0
            if verify_res.status_code == 200 and not still_login:
                print("      -> Login BERHASIL! (Bypass Browser)")
                ctx.is_authenticated = True
                ctx.cookies = browser_data.get("cookies") or {}
            else:
                print("      [!] Browser mengembalikan form login. Login gagal.")
                ctx.verdict = "AUTH_FAILED"
                ctx.aborted = True
        except Exception as e:
            print(f"      [!] Error verifikasi browser: {e}")
            ctx.verdict = "AUTH_FAILED"
            ctx.aborted = True

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Mencoba login ke {ctx.target.login_url}...")

        try:
            res = ctx.client.get(ctx.target.login_url)
            record_status(ctx, res.status_code)
        except Exception as e:
            print(f"      [!] Gagal GET login: {e}")
            ctx.verdict = "AUTH_FAILED"
            ctx.aborted = True
            return

        if ctx.verdict == "BLOCKED":
            print("      [!] Terblokir saat GET login. Berhenti.")
            ctx.aborted = True
            return

        if is_wall_response(res):
            ctx.phpinfo["js_wall"] = True
            print("      [!] Halaman login adalah JS WALL. Beralih ke browser...")
            self._browser_login(ctx)
            return

        tree = HTMLParser(res.text)
        payload = {}
        for node in tree.css("input[type='hidden']"):
            name = node.attributes.get("name")
            if name:
                payload[name] = node.attributes.get("value", "")

        username_field = "username"
        for node in tree.css("input"):
            n = node.attributes.get("name") or ""
            t = (node.attributes.get("type") or "text").lower()
            if not n:
                continue
            if t in ("hidden", "password", "submit", "button", "checkbox", "radio", "file"):
                continue
            if t in ("text", "email") or n.lower() in ("username", "user", "email", "u", "login"):
                username_field = n
                break

        pass_node = tree.css_first("input[type='password']")
        password_field = pass_node.attributes.get("name", "password") if pass_node else "password"
        payload[username_field] = ctx.target.username
        payload[password_field] = ctx.target.password

        # P9-4: resolve form action
        form_action = ctx.target.login_url
        for form in tree.css("form"):
            if form.css_first("input[type='password']"):
                act = form.attributes.get("action")
                if act:
                    form_action = urljoin(ctx.target.login_url, act)
                break
        ctx.phpinfo["login_action"] = form_action
        print(f"      -> Login endpoint dari form action: {form_action}")

        masked = {k: "***" if k == password_field else v for k, v in payload.items()}
        print(f"      [DEBUG] Mengirim data: {masked}")

        try:
            if getattr(ctx.target, "login_format", "form") == "json":
                res = ctx.client.post(form_action, json=payload)
            else:
                res = ctx.client.post(form_action, data=payload)
            record_status(ctx, res.status_code)
        except Exception as e:
            print(f"      [!] Error POST login: {e}")
            ctx.verdict = "AUTH_FAILED"
            ctx.aborted = True
            return

        if ctx.verdict == "BLOCKED":
            print("      [!] Terblokir saat POST login. Berhenti.")
            ctx.aborted = True
            return

        if is_wall_response(res):
            ctx.phpinfo["js_wall"] = True
            print("      [!] Response POST adalah JS WALL. Beralih ke browser...")
            self._browser_login(ctx)
            return

        res_tree = HTMLParser(res.text)
        login_form_gone = len(res_tree.css("input[type='password']")) == 0
        redirect_internal = bool(res.history) and res.status_code == 200
        has_logout = any(w in res.text.lower() for w in ["logout", "sign out", "keluar", "log-out"])

        is_http_success = (redirect_internal and login_form_gone) or (login_form_gone and has_logout)
        if is_http_success:
            print("      -> Login BERHASIL! (HTTP Biasa)")
            ctx.is_authenticated = True
            ctx.cookies = dict(ctx.client.cookies)
            ctx.panel_url = str(res.url)
        else:
            print("      [!] Login HTTP gagal. Mencoba browser...")
            self._browser_login(ctx)