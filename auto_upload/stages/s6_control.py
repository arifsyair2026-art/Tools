# stages/s6_control.py
import re
import random
import string
from core.stage import BaseStage
from core.context import ScanContext
from core.http import record_status

class S6Control(BaseStage):
    @property
    def name(self) -> str: return "Tahap 6 - Kontrol Upload"

    def can_run(self, ctx: ScanContext) -> bool:
        return not ctx.aborted and ctx.gates.get("G-C") == True

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Mencoba upload kontrol...")
        
        form = ctx.active_form
        action_url = form["action_url"]
        field_name = form["file_fields"][0]
        data_fields = form.get("data_fields", {})
        
        # Buat nama unik per-run
        token = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
        sent_filename = f"ctrl_{token}.txt"
        control_content = f"Ini file kontrol {token}".encode('utf-8')
        
        files = {field_name: (sent_filename, control_content, "text/plain")}
        ajax_headers = {"X-Requested-With": "XMLHttpRequest"}
        
        try:
            res = ctx.client.post(action_url, files=files, data=data_fields, headers=ajax_headers)
            record_status(ctx, res.status_code)
            # Cari semua kandidat URL file berekstensi txt/dll di response
            candidates = re.findall(r"""["']?([\w\-/\.%]+\.(?:txt|php\d?|phtml|jpg|png))["']?""", res.text)
            
            stored_url = None
            stored_filename = None
            
            # 1. Uji kandidat dari response
            for cand in candidates:
                test_url = str(ctx.target.base_url).rstrip("/") + "/" + cand.lstrip("/")
                verify_res = ctx.client.get(test_url)
                if verify_res.status_code == 200 and verify_res.content == control_content:
                    stored_url = test_url
                    stored_filename = cand.split("/")[-1]
                    break
            
            # 2. Kalau gagal, coba Blind Probing (karena server suka redirect)
            if not stored_url:
                print("      [~] Kandidat URL tidak valid. Mencoba Blind Probing...")
                
                # C-1: Cek Autoindex dulu sebelum nebak folder
                autoindex_files = ctx.phpinfo.get("autoindex_files", {})
                for d, files in autoindex_files.items():
                    if sent_filename in files:
                        stored_url = str(ctx.target.base_url).rstrip("/") + d + sent_filename
                        stored_filename = sent_filename
                        print(f"      [v] Ditemukan via Autoindex: {stored_url}")
                        break
                
                # Kalau Autoindex tidak nemu, baru Prioritaskan folder action_url
                if not stored_url:
                    from urllib.parse import urlparse
                    parsed_action = urlparse(action_url)
                    action_dir = "/".join(parsed_action.path.split("/")[:-1]) + "/"
                    
                    possible_dirs = [action_dir] + ["/uploads/", "/files/", "/doc/", "/media/", "/images/", "/assets/"]
                    for d in possible_dirs:
                        test_url = str(ctx.target.base_url).rstrip("/") + d + sent_filename
                        verify_res = ctx.client.get(test_url)
                        if verify_res.status_code == 200 and verify_res.content == control_content:
                            stored_url = test_url
                            stored_filename = sent_filename
                            break
            
            # Evaluasi Hasil
            if stored_url:
                print(f"      [v] File kontrol ditemukan di: {stored_url}")
                
                # A-2: Bandingkan nama yang dikirim vs nama yang tersimpan
                # N-6: Simpan nama tersimpan biar bisa dipakai s7
                ctx.gates["stored_name"] = stored_filename
                ctx.gates["stored_url"] = stored_url
                
                if stored_filename == sent_filename:
                    ctx.gates["G-A"] = True
                    ctx.gates["G-B"] = False
                    print("      [v] G-A LOLOS: Nama file dipertahankan.")
                else:
                    ctx.gates["G-A"] = False
                    ctx.gates["G-B"] = True
                    print(f"      [!] G-B TERDETEKSI: Server me-rename file menjadi '{stored_filename}'")
                
                ctx.verdict = "GO"
            else:
                print("      [X] Gagal menemukan file kontrol. Kemungkinan ditolak server.")
                ctx.verdict = "NO-GO"
                ctx.aborted = True
                
        except Exception as e:
            print(f"      [!] Error saat kontrol upload: {e}")
            ctx.aborted = True