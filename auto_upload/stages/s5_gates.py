# stages/s5_gates.py
from core.stage import BaseStage
from core.context import ScanContext
from core.http import record_status, polite_delay, stage_budget_ok
from stages.s6_control import jpeg_bytes, locate_stored_file

MIME_MATRIX = [
    ("no-type", jpeg_bytes(), None),
    ("octet", jpeg_bytes(), "application/octet-stream"),
    ("image", jpeg_bytes(), "image/jpeg"),
]

class S5Gates(BaseStage):
    @property
    def name(self) -> str:
        return "Tahap 5 - Tiga Gerbang"

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Menguji Gerbang G-A, G-B, G-C, dan MIME...")

        if not ctx.upload_forms:
            print("      [!] Tidak ada form upload untuk diuji.")
            ctx.verdict = "NO-GO"
            ctx.evidence.append("Tidak ada form upload terdeteksi")
            ctx.aborted = True
            return

        req_count = 0
        for i, form in enumerate(ctx.upload_forms[:10]):
            if not stage_budget_ok(ctx, 5, req_count):
                print("      [!] Budget request Tahap 5 habis atau diblokir. Berhenti.")
                break
            action_url = form["action_url"]
            field_name = form["file_fields"][0]
            data_fields = form.get("data_fields", {})

            print(f"      -> Menguji Form #{i+1} ({action_url})...")

            written = {}
            probe_name = "probe.a1b2"

            for tag, blob, mime in MIME_MATRIX:
                req_count += 1
                if not stage_budget_ok(ctx, 5, req_count):
                    break
                polite_delay(0.3, 1.0)
                probe_name = f"m{tag}.jpg"
                try:
                    if mime:
                        files = {field_name: (probe_name, blob, mime)}
                    else:
                        files = {field_name: (probe_name, blob)}

                    res = ctx.client.post(action_url, files=files, data=data_fields)
                    record_status(ctx, res.status_code)

                    stored_url, stored_filename = locate_stored_file(
                        ctx, res, probe_name, blob, action_url=action_url, strict=False
                    )
                    written[tag] = (stored_url, stored_filename, res.status_code)
                except Exception as e:
                    print(f"         [!] Error MIME test {tag}: {e}")
                    written[tag] = (None, None, 0)

            ok_tags = [t for t, (u, fn, st) in written.items() if u]

            if not ok_tags:
                print("         [X] G-C GAGAL: tidak ada file probe yang tersimpan. Lanjut form berikutnya...")
                continue

            # P5-2: deteksi MIME gate
            if "image" in ok_tags and "no-type" not in ok_tags and "octet" not in ok_tags:
                ctx.gates["G-MIME"] = True
                print("         [v] G-MIME TERDETEKSI: server hanya menerima image/jpeg")
            else:
                ctx.gates["G-MIME"] = False

            ctx.gates["G-C"] = True
            ctx.active_form = form
            print("         [v] G-C LOLOS: file probe benar-benar tersimpan.")
            break

        if not ctx.active_form:
            print("      [X] Semua form ditolak atau tidak writable.")
            ctx.verdict = "NO-GO"
            ctx.evidence.append("Semua form ditolak atau direktori tidak writable")
            ctx.aborted = True