# stages/s4_form_inventory.py
import time
import random
import re
from selectolax.lexbor import LexborHTMLParser as HTMLParser
from core.stage import BaseStage
from core.context import ScanContext
from urllib.parse import urljoin, urlparse
from core.http import record_status, stage_budget_ok, polite_delay

class S4FormInventory(BaseStage):
    @property
    def name(self) -> str: return "Tahap 4 - Inventarisasi Form"

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Mencari form upload...")
        pending = list(set(ctx.allowed_actions))
        seen = set(pending)

        try:
            with open("payloads/panel_paths.txt") as f:
                brute_names = [l.strip() for l in f if l.strip() and not l.startswith("#")]
        except FileNotFoundError:
            brute_names = ["upload.php", "ajax.php"]

        p = urlparse(ctx.panel_url or ctx.target.base_url)
        panel_dir = "/".join(p.path.split("/")[:-1]) + "/"
        dirs = []
        for d in [panel_dir, "/admin/", "/backend/", "/"]:
            if d not in dirs:
                dirs.append(d)

        brute_set = set()
        for d in dirs:
            for name in brute_names:
                b_url = urljoin(ctx.target.base_url, d + name)
                if b_url not in seen:
                    seen.add(b_url)
                    pending.append(b_url)
                    brute_set.add(b_url)

        i = 0
        while i < len(pending):
            if not stage_budget_ok(ctx, 4, i):
                print("      [!] Budget request Tahap 4 habis atau diblokir. Berhenti.")
                break
            url = pending[i]
            i += 1
            polite_delay(0.3, 1.0)        # P7-5: hormati POLITE_DELAY=0
            try:
                res = ctx.client.get(url)
                record_status(ctx, res.status_code)
                if ctx.aborted:
                    break
                if url in brute_set:
                    if res.status_code == 403:
                        print(f"      [~] Brute {url} -> 403 (ada tapi ditolak)")
                    elif res.status_code in (301, 302, 303, 307):
                        loc = res.headers.get("location", "").lower()
                        if "login" in loc:
                            print(f"      [~] Brute {url} -> {res.status_code} ke login")
                if res.status_code != 200:
                    continue
                tree = HTMLParser(res.text)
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
                        except Exception:
                            pass

                collected_file_names = set()
                for form in tree.css("form"):
                    file_inputs = form.css("input[type='file']")
                    if file_inputs:
                        action_url = urljoin(url, form.attributes.get("action", url))
                        data_fields = {}
                        for inp in form.css("input, textarea, select"):
                            name = inp.attributes.get("name")
                            if not name or inp.attributes.get("type") == "file":
                                continue
                            val = inp.attributes.get("value", "")
                            if inp.tag == "select":
                                sel_opt = inp.css_first("option[selected]") or inp.css_first("option")
                                if sel_opt:
                                    val = sel_opt.attributes.get("value", sel_opt.text(strip=True))
                            elif inp.tag == "textarea":
                                val = inp.text()
                            data_fields[name] = val
                        # P10-1: tombol submit ikut dikirim. Banyak handler PHP
                        # mensyaratkan isset($_POST['save']) sebelum memproses
                        # upload; tanpa ini POST berbalas 200 halaman form dan
                        # handler tidak pernah jalan (false NO-GO).
                        for btn in form.css("button"):
                            bn = btn.attributes.get("name")
                            if not bn or bn in data_fields:
                                continue
                            bv = btn.attributes.get("value")
                            data_fields[bn] = bv if bv else "submit"
                        for sub in form.css("input[type='submit'], input[type='button']"):
                            bn = sub.attributes.get("name")
                            if bn and bn not in data_fields:
                                data_fields[bn] = sub.attributes.get("value") or "submit"
                        for inp in file_inputs:
                            field_name = inp.attributes.get("name")
                            if field_name:
                                collected_file_names.add(field_name)
                                self._add_form(ctx, url, action_url, field_name, data_fields)

                # P5-7: input file di luar <form> (pseudo-form)
                for inp in tree.css("input[type='file']"):
                    field_name = inp.attributes.get("name")
                    if not field_name or field_name in collected_file_names:
                        continue
                    data_fields = {}
                    for gen in tree.css("input[type='hidden'], input[type='text']"):
                        gn = gen.attributes.get("name")
                        if gn and gen.attributes.get("type") != "file":
                            data_fields[gn] = gen.attributes.get("value", "")
                    self._add_form(ctx, url, url, field_name, data_fields)
                    collected_file_names.add(field_name)
            except Exception:
                pass
        if not ctx.upload_forms:
            print("      [!] Tidak ada form upload yang ditemukan.")

    def _add_form(self, ctx, page_url, action_url, field_name, data_fields):
        for existing in ctx.upload_forms:
            if existing["action_url"] == action_url and field_name in existing["file_fields"]:
                return
        form_data = {
            "page_url": page_url,
            "action_url": action_url,
            "method": "POST",
            "file_fields": [field_name],
            "data_fields": data_fields,
            "array_field": field_name.endswith("[]"),
        }
        ctx.upload_forms.append(form_data)
        print(f"      -> FORM DITEMUKAN di {page_url}\n         Action: {action_url} | Field: {field_name}")