# stages/s4_form_inventory.py
import time
import random
import re
from selectolax.lexbor import LexborHTMLParser as HTMLParser
from core.stage import BaseStage
from core.context import ScanContext
from urllib.parse import urljoin

class S4FormInventory(BaseStage):
    @property
    def name(self) -> str: return "Tahap 4 - Inventarisasi Form"

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Mencari form upload...")
        
        urls_to_check = set(ctx.allowed_actions)
        
        # G-5: upload_url dari config jadi prioritas utama
        if ctx.target.upload_url:
            urls_to_check.add(ctx.target.upload_url)

        # G-3: Brute-force nama file panel yang umum
        print("      [~] Melakukan Brute-force nama file panel...")
        brute_names = ["upload.php", "uploader.php", "action/save.php", "ajax.php", "file_upload.php", "media.php", "action/upload.php"]
        base_dir = urljoin(ctx.target.base_url, "/admin/")
        for name in brute_names:
            time.sleep(random.uniform(0.3, 1.0)) # Jeda biar gak dicurigai
            urls_to_check.add(urljoin(base_dir, name))

        # Cek semua URL kandidat
        from core.http import polite_delay
        for url in urls_to_check:
            polite_delay(0.5, 1.5) # C-6: Jeda
            try:
                res = ctx.client.get(url)
                if res.status_code != 200: continue
                
                tree = HTMLParser(res.text)
                
                # G-4: Scan JavaScript untuk endpoint upload
                for script in tree.css("script[src]"):
                    src = script.attributes.get("src")
                    if src:
                        js_url = urljoin(url, src)
                        try:
                            js_res = ctx.client.get(js_url)
                            # Cari pola URL di dalam file .js
                            js_matches = re.findall(r"['\"]([^'\"]*(?:upload|file|media)[^'\"]*\.php)['\"]", js_res.text, re.IGNORECASE)
                            for m in js_matches:
                                js_endpoint = urljoin(url, m)
                                if js_endpoint not in ctx.allowed_actions:
                                    print(f"      [v] Endpoint JS ditemukan: {js_endpoint}")
                                    urls_to_check.add(js_endpoint)
                        except Exception:
                            pass

                # Cari form di HTML
                for form in tree.css("form"):
                    file_inputs = form.css("input[type='file']")
                    if file_inputs:
                        action_url = form.attributes.get("action", url)
                        action_url = urljoin(url, action_url)
                        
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
            print("      [!] Tidak ada form upload yang ditemukan di semua kandidat.")

    def _add_form(self, ctx, page_url, action_url, field_name, data_fields):
        for existing in ctx.upload_forms:
            if existing["action_url"] == action_url and field_name in existing["file_fields"]:
                return
        form_data = {
            "page_url": page_url,
            "action_url": action_url,
            "method": "POST",
            "file_fields": [field_name],
            "data_fields": data_fields
        }
        ctx.upload_forms.append(form_data)
        print(f"      -> FORM DITEMUKAN di {page_url}")
        print(f"         Action: {action_url} | Field: {field_name}")