# stages/s1_recon.py
import re
import random
import string
from core.stage import BaseStage
from core.context import ScanContext
from core.http import polite_delay, is_wall_response, response_signature, matches_baseline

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
        from core.http import attach_wall_guard
        attach_wall_guard(ctx)

        # 1. Baseline soft-404 / wall
        rand_path = "/" + "".join(random.choices(string.ascii_lowercase, k=8))
        try:
            base_res = ctx.client.get(rand_path)
            ctx.phpinfo["baseline"] = response_signature(base_res)
            if is_wall_response(base_res):
                ctx.phpinfo["js_wall"] = True
                body = base_res.text or ""
                title = ""
                import re as _re
                m = _re.search(r"<title>(.*?)</title>", body, _re.I | _re.S)
                if m:
                    title = m.group(1).strip()
                size_kb = len(body) / 1024.0
                print(f"      [!] JS WALL terdeteksi ({size_kb:.1f} KB, title='{title}')")
                print("      -> Semua probe 200 bukan bukti direktori ada")
                ctx.evidence.append(f"JS wall detected: {size_kb:.1f} KB, title='{title}'")
        except Exception as e:
            print(f"      [!] Baseline gagal: {e}")
            ctx.phpinfo["baseline"] = {}

        # 2. Root domain (dengan fallback ke login/panel)
        try:
            res = ctx.client.get("/")
            if is_wall_response(res):
                ctx.phpinfo["js_wall"] = True
            ctx.phpinfo["server"] = res.headers.get("Server", "Unknown")
            ctx.phpinfo["x-powered-by"] = res.headers.get("X-Powered-By", "Unknown")
            print(f"      -> Server: {ctx.phpinfo['server']} | PHP: {ctx.phpinfo['x-powered-by']}")
        except Exception as e:
            print(f"      [!] Gagal koneksi ke base URL '/': {e}")
            fallback = None
            for cand in (ctx.target.login_url, ctx.panel_url):
                if not cand:
                    continue
                try:
                    r2 = ctx.client.get(cand)
                    fallback = cand
                    if is_wall_response(r2):
                        ctx.phpinfo["js_wall"] = True
                    ctx.phpinfo["server"] = r2.headers.get("Server", "Unknown")
                    ctx.phpinfo["x-powered-by"] = r2.headers.get("X-Powered-By", "Unknown")
                    print(f"      [v] Fallback berhasil ke {cand} (status {r2.status_code})")
                    break
                except Exception as e2:
                    print(f"      [!] Fallback {cand} juga gagal: {e2}")
            if not fallback:
                ctx.aborted = True
                return

        # 3. phpinfo (hanya kalau bukan wall)
        if not ctx.phpinfo.get("js_wall"):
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

        # 4. Direktori (pakai baseline; wall/baseline bukan "ada")
        ctx.phpinfo["dirs"] = {}
        ctx.phpinfo["autoindex_files"] = {}
        for folder in UPLOAD_DIR_CANDIDATES:
            polite_delay(0.2, 0.5)
            try:
                res = ctx.client.get(folder)
                if is_wall_response(res) or matches_baseline(res, ctx.phpinfo.get("baseline")):
                    ctx.phpinfo["dirs"][folder] = "wall/baseline"
                    continue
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

        # 5. Source hints (skip kalau wall)
        ctx.phpinfo["source_hints"] = []
        ctx.phpinfo["empty_php_files"] = []
        if not ctx.phpinfo.get("js_wall"):
            for cand in SOURCE_CANDIDATES:
                polite_delay(0.2, 0.5)
                try:
                    res = ctx.client.get(cand)
                    if is_wall_response(res) or matches_baseline(res, ctx.phpinfo.get("baseline")):
                        continue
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