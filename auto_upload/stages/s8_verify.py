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
        
        # A-3: Cari attempt dengan kind="probe"
        probe_attempt = next((a for a in reversed(ctx.attempts) if a.get("kind") == "probe"), None)
        
        if not probe_attempt:
            print("      [!] Tidak ada probe penanda yang berhasil diupload.")
            ctx.verdict = "UPLOAD_OK_NO_EXEC"
            return

        file_url = probe_attempt["url"]
        expected_marker = probe_attempt["marker"]
        
        try:
            res = ctx.client.get(file_url)
            content_type = res.headers.get("content-type", "").lower()
            print(f"      -> GET {file_url}")
            print(f"      -> Content-Type: {content_type}")
            
            is_marker_found = expected_marker in res.text
            is_php_executed = "text/html" in content_type or content_type == "" or "octet-stream" in content_type

            if is_marker_found and is_php_executed:
                print(f"      [v] RCE CONFIRMED! Marker ditemukan: {res.text.strip()}")
                ctx.verdict = "RCE"
                ctx.evidence.append(f"URL: {file_url} | Output: {res.text.strip()}")
            else:
                if not is_marker_found:
                    print("      [X] Marker tidak ditemukan (File tidak dieksekusi).")
                if not is_php_executed:
                    print(f"      [X] File disajikan sebagai {content_type} (REFUTED).")
                ctx.verdict = "UPLOAD_OK_NO_EXEC"
                
        except Exception as e:
            print(f"      [!] Gagal verifikasi: {e}")
            ctx.verdict = "UPLOAD_OK_NO_EXEC"