# stages/s3_permission.py
from core.stage import BaseStage
from core.context import ScanContext

class S3Permission(BaseStage):
    @property
    def name(self) -> str: return "Tahap 3 - Peta Permission"

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Mencoba sweep permission di /admin/index.php?act=...")
        
        # Daftar action yang umum ada di panel admin (Sesuai Workflow lo)
        actions_to_test = ["menu", "list", "add", "insert", "edit", "update", "remove", "upload"]
        
        allowed = []
        for act in actions_to_test:
            url = f"/admin/index.php?act={act}"
            try:
                res = ctx.client.get(url)
                
                # Kalau 200 OK, berarti halaman bisa diakses
                if res.status_code == 200:
                    # Pastikan bukan halaman error bawaan (misal ada kata "denied" atau "tidak ditemukan")
                    if "denied" not in res.text.lower() and "tidak ditemukan" not in res.text.lower():
                        print(f"      -> ALLOWED: {url}")
                        allowed.append(url)
                elif res.status_code == 403:
                    print(f"      -> DENIED : {url} (403)")
            except Exception:
                pass
                
        ctx.allowed_actions = allowed
        if not allowed:
            print("      [!] Peringatan: Tidak ada action yang diizinkan. Cek session login.")