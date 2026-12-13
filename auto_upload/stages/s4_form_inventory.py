# stages/s4_form_inventory.py
from selectolax.lexbor import LexborHTMLParser as HTMLParser
from core.stage import BaseStage
from core.context import ScanContext
from urllib.parse import urljoin

class S4FormInventory(BaseStage):
    @property
    def name(self) -> str: return "Tahap 4 - Inventarisasi Form"

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Mencari form upload di halaman yang diizinkan...")
        
        urls_to_check = list(ctx.allowed_actions)
        extra_urls = ["/admin/product.php", "/admin/products", "/dashboard", "/"]
        
        for u in extra_urls:
            full_url = str(ctx.target.base_url).rstrip("/") + u if u.startswith("/") else u
            if full_url not in urls_to_check:
                urls_to_check.append(full_url)

        for url in urls_to_check:
            try:
                res = ctx.client.get(url)
                tree = HTMLParser(res.text)
                
                # 1. Cari form standar
                for form in tree.css("form"):
                    file_inputs = form.css("input[type='file']")
                    if file_inputs:
                        action_url = form.attributes.get("action", url)
                        action_url = urljoin(url, action_url)
                        
                        # Rekam semua inputan (P2-4 sisa)
                        data_fields = {}
                        for inp in form.css("input, textarea, select"):
                            name = inp.attributes.get("name")
                            if not name or inp.attributes.get("type") == "file":
                                continue
                                
                            val = ""
                            if inp.tag == "select":
                                # Ambil option yang selected, atau option pertama
                                sel_opt = inp.css_first("option[selected]") or inp.css_first("option")
                                if sel_opt:
                                    val = sel_opt.attributes.get("value", sel_opt.text(strip=True))
                            elif inp.tag == "textarea":
                                # Isi textarea ada di dalam tag, bukan atribut value
                                val = inp.text()
                            else:
                                val = inp.attributes.get("value", "")
                                
                            data_fields[name] = val
                                
                        for inp in file_inputs:
                            field_name = inp.attributes.get("name")
                            if field_name:
                                self._add_form(ctx, url, action_url, field_name, data_fields)

                # 2. Cari input file yang "nyelip" di luar <form> (Bootstrap Modal)
                for inp in tree.css("input[type='file']"):
                    field_name = inp.attributes.get("name")
                    if field_name:
                        # Coba cari nilai default dari inputan di sekitarnya (Title, Price)
                        data_fields = {}
                        for general_inp in tree.css("input[type='text'], input[type='number'], input[type='hidden']"):
                            name = general_inp.attributes.get("name")
                            val = general_inp.attributes.get("value", "")
                            if name:
                                data_fields[name] = val
                        self._add_form(ctx, url, url, field_name, data_fields)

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
            "data_fields": data_fields  # <-- Field tambahan disimpan di sini
        }
        ctx.upload_forms.append(form_data)
        print(f"      -> FORM DITEMUKAN di {page_url}")
        print(f"         Action: {action_url} | Field: {field_name} | Data: {list(data_fields.keys())}")