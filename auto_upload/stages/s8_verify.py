# stages/s8_verify.py
import os
import time
import hashlib
from core.stage import BaseStage
from core.context import ScanContext

COMPUTED = "1337"


def _is_executed(res, sent_md5: str):
    ct = (res.headers.get("content-type") or "").lower()
    body = res.text

    if "<?php" in body:
        return False, "body masih berisi '<?php' (source, bukan eksekusi)"

    if sent_md5 and hashlib.md5(res.content).hexdigest() == sent_md5:
        return False, "md5 body == md5 file yang dikirim (statis)"

    if ct.startswith("text/html") and COMPUTED in body:
        return True, "content-type text/html + nilai terhitung 1337"

    if ct.startswith("text/plain"):
        return False, "disajikan text/plain (statis)"

    return False, f"content-type {ct} tanpa bukti eksekusi"


class S8Verify(BaseStage):
    @property
    def name(self) -> str:
        return "Tahap 8 - Verifikasi Eksekusi"

    def can_run(self, ctx: ScanContext) -> bool:
        return not ctx.aborted and len(ctx.attempts) > 0

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Memverifikasi eksekusi file...")

        exec_map = ctx.phpinfo.get("exec_map")
        if exec_map:
            print("      -> Tabel exec_map:")
            for ext, status in exec_map.items():
                print(f"         {ext:8s} : {status}")

        probe_attempt = next(
            (a for a in reversed(ctx.attempts) if a.get("kind") == "probe"),
            None
        )

        if not probe_attempt:
            print("      [!] Tidak ada attempt probe untuk diverifikasi.")
            ctx.verdict = "UPLOAD_OK_NO_EXEC"
            return

        file_url = probe_attempt["url"]
        sent_md5 = probe_attempt.get("sent_md5")
        initial_executed = probe_attempt.get("initial_executed", False)
        recheck_wait = int(os.environ.get("RCE_RECHECK_WAIT", "60"))

        try:
            res = ctx.client.get(file_url)
            ct = (res.headers.get("content-type") or "").lower()
            print(f"      -> GET {file_url}")
            print(f"      -> Content-Type: {ct}")

            ok, reason = _is_executed(res, sent_md5)
            if not ok and initial_executed:
                ok = True
                reason = "dieeksekusi saat upload (1337 terlihat di Tahap 7)"

            if ok:
                print(f"      [v] RCE CONFIRMED! {reason}")
                print(f"      -> Body: {res.text.strip()[:200]}")
                ctx.verdict = "RCE"
                ctx.evidence.append(f"URL: {file_url} | Output: {res.text.strip()[:200]}")

                # P5-16: re-fetch setelah jeda untuk deteksi scanner konten
                if recheck_wait > 0:
                    print(f"      [~] Menunggu {recheck_wait}s untuk cek persistensi...")
                    time.sleep(recheck_wait)
                    try:
                        recheck = ctx.client.get(file_url)
                        if recheck.status_code in (404, 410) or len(recheck.content) == 0:
                            print(f"      [!] File HILANG setelah {recheck_wait}s -> RCE_THEN_DELETED")
                            ctx.verdict = "RCE_THEN_DELETED"
                            ctx.evidence.append(f"{file_url} hilang setelah {recheck_wait}s")
                            ctx.evidence.append("Saran: mode --persist (loader bersih + engine .hex)")
                        else:
                            print(f"      [v] File masih ada setelah {recheck_wait}s -> RCE permanen")
                    except Exception as e:
                        print(f"      [!] Error re-check: {e}")
            else:
                print(f"      [X] Bukan eksekusi: {reason}")
                ctx.verdict = "UPLOAD_OK_NO_EXEC"
                ctx.evidence.append(f"URL: {file_url} | {reason}")

        except Exception as e:
            print(f"      [!] Gagal verifikasi: {e}")
            ctx.verdict = "UPLOAD_OK_NO_EXEC"