# stages/s1_recon.py
import re
from core.stage import BaseStage
from core.context import ScanContext

class S1Recon(BaseStage):
    @property
    def name(self) -> str: return "Tahap 1 - Profil Target"

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Menganalisis {ctx.target.base_url}...")
        
        # 1. Ambil header dari halaman utama
        try:
            res = ctx.client.get("/")
            server = res.headers.get("Server", "Unknown")
            powered = res.headers.get("X-Powered-By", "Unknown")
            ctx.phpinfo["server"] = server
            ctx.phpinfo["x-powered-by"] = powered
            print(f"      -> Server: {server} | PHP: {powered}")
        except Exception as e:
            print(f"      [!] Gagal koneksi ke base URL: {e}")
            ctx.aborted = True
            return

        # 2. Cek phpinfo.php
        try:
            res = ctx.client.get("/phpinfo.php")
            if res.status_code == 200 and "PHP Version" in res.text:
                print("      -> phpinfo.php DITEMUKAN! (Mengekstrak info...)")
                # Ekstrak info pakai regex sederhana (sesuai mock server kita)
                import re
                # Ekstrak disable_functions
                df_match = re.search(r"disable_functions.*?</td><td class=\"v\">(.*?)</td>", res.text, re.DOTALL)
                if not df_match:
                     df_match = re.search(r"disable_functions:\s*([^\n<]+)", res.text)
                
                if df_match:
                    val = df_match.group(1).replace("<i>", "").replace("</i>", "").strip()
                    if val.lower() in ["no value", "", "-"]:
                        ctx.phpinfo["disable_functions"] = "EMPTY (Bahaya!)"
                    else:
                        ctx.phpinfo["disable_functions"] = val
                
                # Ekstrak open_basedir
                ob_match = re.search(r"open_basedir.*?</td><td class=\"v\">(.*?)</td>", res.text, re.DOTALL)
                if not ob_match:
                     ob_match = re.search(r"open_basedir:\s*([^\n<]+)", res.text)
                     
                if ob_match:
                    val = ob_match.group(1).replace("<i>", "").replace("</i>", "").strip()
                    if val.lower() in ["no value", "", "-"]:
                        ctx.phpinfo["open_basedir"] = "EMPTY (Bahaya!)"
                    else:
                        ctx.phpinfo["open_basedir"] = val
                ctx.evidence.append("phpinfo.php terekspos")
        except Exception:
            pass

        # 3. Cek direktori upload (403 vs 404)
        for folder in ["/uploads/", "/images/", "/data/"]:
            try:
                res = ctx.client.get(folder)
                if res.status_code == 403:
                    print(f"      -> Direktori {folder} ada (403 Forbidden)")
                elif res.status_code == 200:
                    print(f"      -> Direktori {folder} ada (200 OK - Mungkin autoindex)")
            except Exception:
                pass