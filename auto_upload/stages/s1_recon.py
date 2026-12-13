# stages/s1_recon.py
import re
from core.stage import BaseStage
from core.context import ScanContext

class S1Recon(BaseStage):
    @property
    def name(self) -> str: return "Tahap 1 - Profil Target"

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Menganalisis {ctx.target.base_url}...")
        
        try:
            res = ctx.client.get("/")
            ctx.phpinfo["server"] = res.headers.get("Server", "Unknown")
            ctx.phpinfo["x-powered-by"] = res.headers.get("X-Powered-By", "Unknown")
            print(f"      -> Server: {ctx.phpinfo['server']} | PHP: {ctx.phpinfo['x-powered-by']}")
        except Exception as e:
            print(f"      [!] Gagal koneksi ke base URL: {e}")
            ctx.aborted = True
            return

        # C-4: Parsing phpinfo nilai mentah
        try:
            res = ctx.client.get("/phpinfo.php")
            if res.status_code == 200 and "PHP Version" in res.text:
                print("      -> phpinfo.php DITEMUKAN! (Mengekstrak info...)")
                
                df_match = re.search(r"disable_functions.*?</td><td class=\"v\">(.*?)</td>", res.text, re.DOTALL) or re.search(r"disable_functions:\s*([^\n<]+)", res.text)
                if df_match:
                    val = df_match.group(1).replace("<i>", "").replace("</i>", "").strip()
                    ctx.phpinfo["disable_functions_raw"] = val
                    ctx.phpinfo["disable_functions_empty"] = val.lower() in ["no value", "", "-"]
                
                ob_match = re.search(r"open_basedir.*?</td><td class=\"v\">(.*?)</td>", res.text, re.DOTALL) or re.search(r"open_basedir:\s*([^\n<]+)", res.text)
                if ob_match:
                    val = ob_match.group(1).replace("<i>", "").replace("</i>", "").strip()
                    ctx.phpinfo["open_basedir_raw"] = val
                    ctx.phpinfo["open_basedir_empty"] = val.lower() in ["no value", "", "-"]
        except Exception:
            pass

        # E-4: Cek direktori & Autoindex
        ctx.phpinfo["dirs"] = {}
        for folder in ["/uploads/", "/images/", "/data/", "/files/"]:
            try:
                res = ctx.client.get(folder)
                ctx.phpinfo["dirs"][folder] = res.status_code
                
                if res.status_code == 403:
                    print(f"      -> Direktori {folder} ada (403 Forbidden)")
                elif res.status_code == 200:
                    if "Index of /" in res.text:
                        print(f"      -> Direktori {folder} ada (200 OK - AUTOINDEX LISTED)")
                        ctx.phpinfo["autoindex"] = True
                    else:
                        print(f"      -> Direktori {folder} ada (200 OK)")
            except Exception:
                pass