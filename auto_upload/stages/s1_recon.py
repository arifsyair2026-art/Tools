# stages/s1_recon.py
import re
from core.stage import BaseStage
from core.context import ScanContext
from core.http import polite_delay

SOURCE_PATTERNS = [
    "function upload", "move_uploaded_file", "in_array",
    "pathinfo", "uniqid", "$_FILES", "imagecreatefrom",
    "getimagesize", "file_put_contents", "basename(", "filesize("
]

SOURCE_CANDIDATES = [
    "/includes/functions.php", "/includes/upload.php",
    "/functions.php", "/config/database.php",
    "/upload.php", "/api/upload.php",
    "/inc/functions.php", "/admin/includes/functions.php",
]

UPLOAD_DIR_CANDIDATES = [
    "/uploads/", "/images/", "/files/", "/data/",
    "/gallery/", "/uploads/gallery/", "/media/", "/assets/"
]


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

        # phpinfo
        try:
            res = ctx.client.get("/phpinfo.php")
            if res.status_code == 200 and "PHP Version" in res.text:
                print("      -> phpinfo.php DITEMUKAN!")
                df_match = re.search(r"disable_functions.*?</td><td class=\"v\">(.*?)</td>", res.text, re.DOTALL) or re.search(r"disable_functions:\s*([^\n<]*)", res.text)
                if df_match:
                    val = df_match.group(1).replace("<i>", "").replace("</i>", "").strip()
                    ctx.phpinfo["disable_functions_raw"] = val
                    ctx.phpinfo["disable_functions_empty"] = val.lower() in ["no value", "", "-"]

                ob_match = re.search(r"open_basedir.*?</td><td class=\"v\">(.*?)</td>", res.text, re.DOTALL) or re.search(r"open_basedir:\s*([^\n<]*)", res.text)
                if ob_match:
                    val = ob_match.group(1).replace("<i>", "").replace("</i>", "").strip()
                    ctx.phpinfo["open_basedir_raw"] = val
                    ctx.phpinfo["open_basedir_empty"] = val.lower() in ["no value", "", "-"]
        except Exception:
            pass

        # P5-9 + P5-15: probe direktori + autoindex
        ctx.phpinfo["dirs"] = {}
        ctx.phpinfo["autoindex_files"] = {}
        for folder in UPLOAD_DIR_CANDIDATES:
            polite_delay(0.2, 0.5)
            try:
                res = ctx.client.get(folder)
                ctx.phpinfo["dirs"][folder] = res.status_code

                if res.status_code == 403:
                    print(f"      -> Direktori {folder} ada (403)")
                elif res.status_code == 200:
                    if "Index of /" in res.text:
                        print(f"      -> Direktori {folder} 200 AUTOINDEX")
                        ctx.phpinfo["autoindex"] = True
                        files = re.findall(r'href="([^"?]+)"', res.text)
                        files = [f for f in files if not f.startswith("?") and f not in ("../", "./")]
                        ctx.phpinfo["autoindex_files"][folder] = files
                        print(f"         -> {len(files)} file di autoindex")
                    else:
                        print(f"      -> Direktori {folder} ada (200)")
            except Exception:
                pass

        # P5-13: source hints (source disclosure check)
        ctx.phpinfo["source_hints"] = []
        ctx.phpinfo["empty_php_files"] = []
        for cand in SOURCE_CANDIDATES:
            polite_delay(0.2, 0.5)
            try:
                res = ctx.client.get(cand)
                if res.status_code != 200:
                    continue
                if "<?php" in res.text:
                    matched = [p for p in SOURCE_PATTERNS if p in res.text]
                    ctx.phpinfo["source_hints"].append({
                        "url": cand, "patterns": matched, "snippet": res.text[:2000]
                    })
                    print(f"      [!!] SOURCE DISCLOSURE: {cand} ({matched})")
                elif len(res.content) == 0:
                    ctx.phpinfo["empty_php_files"].append(cand)
            except Exception:
                pass