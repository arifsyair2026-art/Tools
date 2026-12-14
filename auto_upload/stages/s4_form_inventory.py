# stages/s4_form_inventory.py
import time
import random
import re
from selectolax.lexbor import LexborHTMLParser as HTMLParser
from core.stage import BaseStage
from core.context import ScanContext
from urllib.parse import urljoin, urlparse
from core.http import record_status

class S4FormInventory(BaseStage):
    @property
    def name(self) -> str: return "Tahap 4 - Inventarisasi Form"

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Mencari form upload...")
        
        # P4-4: Pake List, jangan Set (biar gak error saat nambah URL)
        pending = list(set(ctx.allowed_actions))
        seen = set(pending)
        
        # P4-3: Baca dari file payloads/panel_paths.txt
        try:
            with open("payloads/panel_paths.txt") as f:
                brute_names = [l.strip() for l in f if l.strip() and not l.startswith("#")]
        except FileNotFoundError:
            brute_names = ["upload.php", "ajax.php"]
            
        p = urlparse(ctx.panel_url or ctx.target.base_url)
        panel_dir = "/".join(p.path.split("/")[:-1]) + "/"
        
        for name in brute_names:
            b_url = urljoin(ctx.target.base_url, panel_dir + name)
            if b_url not in seen:
                seen.add(b_url)
                pending.append(b_url)
            
        i = 0
        while i < len(pending):
            url = pending[i]
            i += 1
            time.sleep(random.uniform(0.3, 1.0))
            
            try:
                res = ctx.client.get(url)
                if res.status_code != 200: continue
                record_status(ctx, res.status_code)
                
                tree = HTMLParser(res.text)
                
                # Scan JS
                for script in tree.css("script[src]"):
                    src = script.attributes.get("src")
                    if src:
                        js_url = urljoin(url, src)
                        try:
                            js_res = ctx.client.get(js_url)
                            js_matches = re.findall(r"['\"]([^'\"]*(?:upload|file|media)[^'\"]*\.php)['\"]", js_res.text, re.IGNORECASE)
                            for m in js_matches:
                                js_endpoint = urljoin(url, m)
                                if js_endpoint not in seen:
                                    seen.add(js_endpoint)
                                    pending.append(js_endpoint)
                                    print(f"      [v] Endpoint JS ditemukan: {js_endpoint}")
                        except Exception: pass

                for form in tree.css("form"):
                    file_inputs = form.css("input[type='file']")
                    if file_inputs:
                        action_url = urljoin(url, form.attributes.get("action", url))
                        data_fields = {}
                        for inp in form.css("input, textarea, select"):
                            name = inp.attributes.get("name")
                            if not name or inp.attributes.get("type") == "file": continue
                            val = inp.attributes.get("value", "")
                            if inp.tag == "select":
                                sel_opt = inp.css_first("option[selected]") or inp.css_first("option")
                                if sel_opt: val = sel_opt.attributes.get("value", sel_opt.text(strip=True))
                            elif inp.tag == "textarea":
                                val = inp.text()
                            data_fields[name] = val
                                
                        for inp in file_inputs:
                            field_name = inp.attributes.get("name")
                            if field_name:
                                self._add_form(ctx, url, action_url, field_name, data_fields)
            except Exception:
                pass
                
        if not ctx.upload_forms:
            print("      [!] Tidak ada form upload yang ditemukan.")

    def _add_form(self, ctx, page_url, action_url, field_name, data_fields):
        for existing in ctx.upload_forms:
            if existing["action_url"] == action_url and field_name in existing["file_fields"]:
                return
        form_data = {"page_url": page_url, "action_url": action_url, "method": "POST", "file_fields": [field_name], "data_fields": data_fields}
        ctx.upload_forms.append(form_data)
        print(f"      -> FORM DITEMUKAN di {page_url}\n         Action: {action_url} | Field: {field_name}")