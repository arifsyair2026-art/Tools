# stages/s5_gates.py
from core.stage import BaseStage
from core.context import ScanContext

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
        for i, form in enumerate(ctx.upload_forms):
            action_url = form["action_url"]
            field_name = form["file_fields"][0]
            data_fields = form.get("data_fields", {})
            
            print(f"      -> Menguji Form #{i+1} ({action_url})...")
            files = {field_name: ("probe.a1b2", b"Probe", "application/octet-stream")}
            
            try:
                res = ctx.client.post(action_url, files=files, data=data_fields)
                
                if "Permission denied" in res.text or res.status_code in [403, 404]:
                    print(f"         [X] G-C GAGAL di form ini (Permission denied / 403). Lanjut form berikutnya...")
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
            ctx.aborted = True