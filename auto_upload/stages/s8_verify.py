# stages/s8_verify.py
from core.stage import BaseStage
from core.context import ScanContext

class S8Verify(BaseStage):
    @property
    def name(self) -> str: return "Tahap 8 - Verifikasi Eksekusi"

    def can_run(self, ctx: ScanContext) -> bool:
        return not ctx.aborted and len(ctx.attempts) > 0

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Memverifikasi eksekusi file...")
        
        attempt = ctx.attempts[-1]
        file_url = attempt["url"]
        # Ambil marker dinamis dari Tahap 7 (kalau ada)
        expected_marker = attempt.get("marker", "P-1337-") 
        
        try:
            res = ctx.client.get(file_url)
            
            content_type = res.headers.get("content-type", "").lower()
            print(f"      -> GET {file_url}")
            print(f"      -> Content-Type: {content_type}")
            
            # P1-1: Cari marker dinamis yang kita buat
            # P1-2: Logika Content-Type yang benar (text/html ATAU kosong)
            is_marker_found = expected_marker in res.text
            is_php_executed = "text/html" in content_type or content_type == "" or "octet-stream" in content_type

            if is_marker_found and is_php_executed:
                print(f"      [v] RCE CONFIRMED! Marker ditemukan: {res.text.strip()}")
                ctx.verdict = "RCE"
                ctx.evidence.append(f"URL: {file_url} | Output: {res.text.strip()}")
            else:
                if not is_marker_found:
                    print("      [X] Marker terhitung tidak ditemukan (File mungkin tidak dieksekusi).")
                if not is_php_executed:
                    print(f"      [X] File disajikan sebagai {content_type} (REFUTED: Bukan RCE).")
                
                ctx.verdict = "UPLOAD_OK_NO_EXEC"
                
        except Exception as e:
            print(f"      [!] Gagal verifikasi: {e}")
            ctx.verdict = "UPLOAD_OK_NO_EXEC"