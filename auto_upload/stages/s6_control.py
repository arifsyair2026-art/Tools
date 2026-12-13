# stages/s6_control.py
import re
from core.stage import BaseStage
from core.context import ScanContext

class S6Control(BaseStage):
    @property
    def name(self) -> str: return "Tahap 6 - Kontrol Upload"

    def can_run(self, ctx: ScanContext) -> bool:
        return not ctx.aborted and ctx.gates.get("G-C") == True

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Mencoba upload kontrol (.txt)...")
        
        form = ctx.active_form
        action_url = form["action_url"]
        field_name = form["file_fields"][0]
        
        control_filename = "ctrl.txt"
        control_content = b"Ini file kontrol yang aman."
        
        files = {field_name: (control_filename, control_content, "text/plain")}
        
        # Trik 1: Kirim header AJAX (kadang server cuma ngebalas JSON kalau ada header ini)
        ajax_headers = {"X-Requested-With": "XMLHttpRequest"}
        
        try:
            # P2-4: Kirim data_fields (Title, Price) bareng file
            res = ctx.client.post(action_url, files=files, data=form.get("data_fields", {}), headers=ajax_headers)  
            
            # P0-2: Cari URL KHUSUS yang mengandung nama file ctrl.txt
            match = re.search(r"['\"]?([a-zA-Z0-9_\-/\.]*ctrl\.txt)['\"]?", res.text)
            
            file_url = None
            
            if match:
                file_path = match.group(1)
                if not file_path.startswith("/"):
                    file_path = "/" + file_path
                file_url = str(ctx.target.base_url).rstrip("/") + file_path
                print(f"      -> URL ditemukan di response: {file_url}")
                
                # Verifikasi G-A / G-B
                if control_filename not in file_url:
                    print(f"      [!] G-B TERDETEKSI: Server me-rename file jadi {file_url.split('/')[-1]}")
                    ctx.gates["G-A"] = False
                    ctx.gates["G-B"] = True
                else:
                    ctx.gates["G-A"] = True
                    ctx.gates["G-B"] = False
            else:
                # Trik 2: BLIND PROBING (Tebak URL karena server cuma ngasih redirect)
                print("      [~] Server tidak membalas URL. Mencoba Blind Probing (Tebak lokasi)...")
                possible_dirs = ["/uploads/", "/files/", "/doc/", "/media/", "/images/", "/assets/"]
                for d in possible_dirs:
                    test_url = str(ctx.target.base_url).rstrip("/") + d + control_filename
                    check = ctx.client.get(test_url)
                    if check.status_code == 200 and b"Ini file kontrol" in check.content:
                        file_url = test_url
                        print(f"      [v] BINGO! Blind probing berhasil: {file_url}")
                        break
                
            # Verifikasi GET Final
            if file_url:
                print(f"      -> Memverifikasi isi file di {file_url}")
                verify_res = ctx.client.get(file_url)
                if verify_res.status_code == 200 and b"Ini file kontrol" in verify_res.content:
                    print("      [v] KONTROL SUKSES: File utuh dan bisa diakses (GO).")
                    ctx.verdict = "GO"
                else:
                    print("      [X] Kontrol gagal: File tidak bisa diakses atau isinya berubah.")
                    ctx.verdict = "NO-GO"
                    ctx.aborted = True
            else:
                print("      [X] Blind probing gagal. File mungkin ditolak (kurang field Title/Price).")
                print(f"      [DEBUG] Response Server:\n{res.text[:300]}")
                ctx.verdict = "NO-GO"
                ctx.aborted = True
                
        except Exception as e:
            print(f"      [!] Error saat kontrol upload: {e}")
            ctx.aborted = True