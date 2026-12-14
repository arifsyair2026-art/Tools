# stages/s9_bypass.py
from core.stage import BaseStage
from core.context import ScanContext

class S9Bypass(BaseStage):
    @property
    def name(self) -> str: return "Tahap 9 - Bypass"

    def can_run(self, ctx: ScanContext) -> bool:
        return ctx.verdict == "BLOCKED" or (
            not ctx.aborted and ctx.verdict in ["UPLOAD_OK_NO_EXEC", "NO-GO"]
        )

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Menganalisis strategi bypass...")
        
        # N-9: Cek 3 status terakhir dari http_statuses
        recent_statuses = ctx.http_statuses[-3:]
        
        if len(recent_statuses) >= 3 and all(s in [403, 429, 500] for s in recent_statuses):
            print("      [X] B5: Terdeteksi pemblokiran WAF/IP berulang (403/429/500).")
            print("      -> Berhenti otomatis untuk menghindari IP ban (X5).")
            ctx.verdict = "BLOCKED"
            ctx.aborted = True
            return

        if ctx.verdict == "UPLOAD_OK_NO_EXEC":
            print("      [!] File terupload tapi tidak dieksekusi.")
            print("      [i] B1/B2 (Base64 WAF Bypass) membutuhkan langkah MANUAL.")
        elif ctx.verdict == "NO-GO":
            print("      [!] Form upload ditolak. Coba cari form lain.")