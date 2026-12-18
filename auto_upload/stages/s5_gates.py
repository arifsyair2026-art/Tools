# stages/s5_gates.py
import random
import string
from core.stage import BaseStage
from core.context import ScanContext
from core.http import record_status, polite_delay, stage_budget_ok
from stages.s6_control import jpeg_bytes, locate_stored_file, snapshot_files, listing_pages

# P6-2: nama BERBEDA per varian supaya httpx tidak otomatis set image/jpeg dari ekstensi
MIME_MATRIX = [
    ("no-type", "mprobe.a1b2", None),                      # ext tak dikenal -> tanpa type
    ("octet",   "mprobe.a1b2", "application/octet-stream"),
    ("image",   "mprobe.php",  "image/jpeg"),              # nama .php, MIME palsu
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

            pages = listing_pages(ctx, form)
            before = snapshot_files(ctx, pages)

            # P7-6: nama probe WAJIB unik per run. Nama statis membuat run
            # kedua melihat artefak run pertama di snapshot -> REJECTED palsu.
            tok = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
            matrix = [(tag, name.replace("mprobe", "mprobe" + tok), mime)
                      for tag, name, mime in MIME_MATRIX]

            written = {}
            for tag, probe_name, mime in matrix:
                req_count += 1
                if not stage_budget_ok(ctx, 5, req_count):
                    break
                polite_delay(0.3, 0.8)

                try:
                    blob = jpeg_bytes()
                    if mime:
                        files = {field_name: (probe_name, blob, mime)}
                    else:
                        files = {field_name: (probe_name, blob)}

                    res = ctx.client.post(action_url, files=files, data=data_fields)
                    record_status(ctx, res.status_code)

                    stored_url, stored_filename = locate_stored_file(
                        ctx, res, probe_name, blob,
                        action_url=action_url, strict=False,
                        before_snapshot=before, pages=pages
                    )
                    written[tag] = (stored_url, stored_filename, res.status_code)
                    if stored_url:                          # P7-6: catat artefak
                        ctx.attempts.append({
                            "kind": "mime-probe",
                            "filename": stored_filename,
                            "posted_to": action_url,
                            "url": stored_url,
                            "marker": tag,
                            "status": res.status_code,
                        })
                    print(f"         MIME[{tag}] {probe_name} -> {'STORED' if stored_url else 'REJECTED'}")
                except Exception as e:
                    print(f"         [!] Error MIME test {tag}: {e}")
                    written[tag] = (None, None, 0)

            result = {t: bool(v[0]) for t, v in written.items()}
            ctx.phpinfo["mime_matrix"] = result
            print(f"      -> MIME matrix: {result}")

            ok_tags = [t for t, (u, fn, st) in written.items() if u]
            if not ok_tags:
                print("         [X] G-C GAGAL: tidak ada file probe yang tersimpan. Lanjut form berikutnya...")
                continue

            # P6-2: G-MIME True kalau hanya image yang lolos, ATAU image lolos sementara octet gagal
            if result.get("image") and not result.get("octet"):
                ctx.gates["G-MIME"] = True
                print("         [v] G-MIME TERDETEKSI: server hanya menerima image/jpeg")
            else:
                ctx.gates["G-MIME"] = False

            ctx.gates["G-C"] = True
            # P8-4: SEMUA form yang bisa menulis dikumpulkan, bukan berhenti di
            # form pertama. Kalau form pertama nanti gagal di kontrol/payload,
            # tahap berikutnya masih punya kandidat lain.
            ctx.usable_forms.append(form)
            if ctx.active_form is None:
                ctx.active_form = form
            print(f"         [v] G-C LOLOS: file probe tersimpan ({len(ctx.usable_forms)} form layak).")

        if not ctx.active_form:
            print("      [X] Semua form ditolak atau tidak writable.")
            ctx.verdict = "NO-GO"
            ctx.evidence.append("Semua form ditolak atau direktori tidak writable")
            ctx.aborted = True