# stages/s5_gates.py
from core.stage import BaseStage
from core.context import ScanContext
from core.http import record_status
import time

class S5Gates(BaseStage):
    @property
    def name(self) -> str: return "Tahap 5 - Tiga Gerbang"

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Menguji Gerbang G-A, G-B, dan G-C...")
        
        if not ctx.upload_forms:
            print("      [!] Tidak ada form upload untuk diuji.")
            ctx.aborted = True
            return

        # P2-8: Loop semua form, jangan cuma form pertama
        for i, form in enumerate(ctx.upload_forms[:10]): # C-3: Batasi maks 10 form
            action_url = form["action_url"]
            field_name = form["file_fields"][0]
            data_fields = form.get("data_fields", {})
            
            print(f"      -> Menguji Form #{i+1} ({action_url})...")
            files = {field_name: ("probe.a1b2", b"Probe", "application/octet-stream")}
            
            from core.http import polite_delay
            polite_delay() # C-6: Jeda
            
            try:
                res = ctx.client.post(action_url, files=files, data=data_fields)
                
                # C-6: Tangani 429 Retry-After
                if res.status_code == 429:
                    retry_after = int(res.headers.get("Retry-After", 5))
                    print(f"      [!] Terkena Rate Limit (429). Menunggu {retry_after} detik...")
                    time.sleep(min(retry_after, 60)) # Maksimal 60 detik
                
                record_status(ctx, res.status_code)
                if "Permission denied" in res.text or res.status_code in [400, 403, 404, 429, 500]:
                    print(f"         [X] G-C GAGAL di form ini (Status: {res.status_code}). Lanjut form berikutnya...")
                    continue # Coba form berikutnya
                else:
                    print(f"         [v] G-C LOLOS di form ini!")
                    ctx.gates["G-C"] = True
                    ctx.active_form = form # KUNCI FORM INI UNTUK TAHAP 6 & 7
                    break # Stop loop, kita udah dapet form yang bisa ditembus
            except Exception as e:
                print(f"         [!] Error: {e}")
                continue

        if not ctx.active_form:
            print("      [X] Semua form ditolak atau tidak writable.")
            ctx.verdict = "NO-GO"
            ctx.aborted = True