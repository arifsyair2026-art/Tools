# stages/s9_bypass.py
from core.stage import BaseStage
from core.context import ScanContext

class S9Bypass(BaseStage):
    @property
    def name(self) -> str: return "Tahap 9 - Bypass"

    def can_run(self, ctx: ScanContext) -> bool:
        return not ctx.aborted and ctx.verdict in ["UPLOAD_OK_NO_EXEC", "BLOCKED"]

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Menganalisis strategi bypass untuk {ctx.verdict}...")
        
        # Cek apakah ada indikasi diblokir WAF (403 / 429)
        blocked_attempts = sum(1 for a in ctx.attempts if a.get("status") in [403, 429, 500])
        
        if blocked_attempts >= 3:
            print("      [X] B5: Terdeteksi pemblokiran WAF/IP berulang.")
            print("      -> Berhenti otomatis untuk menghindari IP ban (X5).")
            ctx.aborted = True
            return

        if ctx.verdict == "UPLOAD_OK_NO_EXEC":
            print("      [!] File berhasil diupload tapi tidak dieksekusi.")
            print("      [i] B1/B2 (Base64 WAF Bypass) membutuhkan langkah MANUAL:")
            print("          1. Cari form upload lain di halaman admin.")
            print("          2. Jika sudah punya shell kecil, upload via base64 chunking.")
        else:
            print("      [!] Form upload ditolak. Coba cari form lain atau cek hak akses role.")