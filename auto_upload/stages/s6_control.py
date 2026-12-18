# stages/s6_control.py
import re
import random
import string
from urllib.parse import urlparse
from core.stage import BaseStage
from core.context import ScanContext
from core.http import record_status, polite_delay

FILE_TOK = r"[\w\-/\.%]+\.(?:jpe?g|png|gif|webp|php\d?|phtml|phar|inc|txt|pdf)"

def jpeg_bytes():
    """1x1 JPEG minimum yang valid untuk getimagesize."""
    return bytes.fromhex(
        "ffd8ffe000104a46494600010100000100010000ffdb004300"
        "080606070605080707070909080a0c140d0c0b0b0c1912130f"
        "141d1a1f1e1d1a1c1c20242e2720222c231c1c2837292c30"
        "313434341f27393d38323c2e333432ffc0000b08000100010101"
        "1100ffc4001f0000010501010101010100000000000000000102"
        "030405060708090a0bffc400b510000201030302040305050404"
        "0000017d010203000411051221314106135161072271143281"
        "91a1082342b1c11552d1f02433627282090a161718191a252627"
        "28292a3435363738393a434445464748494a535455565758595a"
        "636465666768696a737475767778797a838485868788898a9293"
        "94959698999aa2a3a4a5a6a7a8a9aab2b3b4b5b6b7b8b9bac2c3"
        "c4c5c6c7c8c9cad2d3d4d5d6d7d8d9dae1e2e3e4e5e6e7e8e9"
        "eaf1f2f3f4f5f6f7f8f9faffda0008010100003f00fbfc8a28a2"
        "80ffd9"
    )


def snapshot_files(ctx, pages):
    """Kumpulan nama file yang terlihat di halaman panel (img/link)."""
    seen = set()
    for page in pages:
        if not page:
            continue
        try:
            r = ctx.client.get(page)
            if r.status_code != 200:
                continue
            for m in re.findall(FILE_TOK, r.text, re.I):
                seen.add(m.rsplit("/", 1)[-1])
        except Exception:
            pass
    return seen


def listing_pages(ctx, form):
    pages = [form.get("page_url"), ctx.panel_url, str(ctx.target.base_url).rstrip("/") + "/"]
    out = []
    for p in pages:
        if p and p not in out:
            out.append(p)
    return out


def locate_stored_file(ctx, res, sent_filename, expected_content,
                       action_url=None, strict=True,
                       before_snapshot=None, pages=None):
    """Cari URL file tersimpan: response, listing diff, autoindex, blind probing."""
    base = str(ctx.target.base_url).rstrip("/")

    # 1. Nama persis di response, lalu kandidat umum
    candidates = []
    for c in re.findall(r"""["']?([\w\-/\.%]*""" + re.escape(sent_filename) + r""")["']?""", res.text):
        if c not in candidates:
            candidates.append(c)
    for c in re.findall(r"""["']?([\w\-/\.%]+\.(?:txt|php\d?|phtml|phar|jpg|jpeg|png|gif|inc|shtml))["']?""", res.text):
        if c not in candidates:
            candidates.append(c)

    if before_snapshot is not None:
        candidates = [
            c for c in candidates
            if c.rsplit("/", 1)[-1] not in before_snapshot
        ]

    for cand in candidates:
        test_url = cand if cand.startswith("http") else base + "/" + cand.lstrip("/")
        try:
            vr = ctx.client.get(test_url)
            if vr.status_code == 200 and (vr.content == expected_content if strict else len(vr.content) > 0):
                return test_url, cand.split("/")[-1]
        except Exception:
            pass

    # 2. P6-1: Listing diff (kalau response 302 tanpa URL / rename uniqid)
    if before_snapshot is not None and pages:
        after = snapshot_files(ctx, pages)
        new_files = after - before_snapshot
        if action_url:
            parsed_action = urlparse(action_url)
            action_dir = "/".join(parsed_action.path.split("/")[:-1]) + "/"
        else:
            action_dir = "/"
        dirs = [action_dir, "/uploads/gallery/", "/uploads/", "/gallery/",
                "/files/", "/images/", "/media/", "/assets/", "/"]
        seen_dir = set()
        for name in new_files:
            for d in dirs:
                if d in seen_dir:
                    continue
                seen_dir.add(d)
                cand = base + d + name
                try:
                    vr = ctx.client.get(cand)
                    if vr.status_code == 200 and (vr.content == expected_content if strict else len(vr.content) > 0):
                        print(f"      [v] Ditemukan lewat listing diff: {cand}")
                        return cand, name
                except Exception:
                    pass

    # 3. Autoindex
    autoindex_files = ctx.phpinfo.get("autoindex_files", {})
    for d, files in autoindex_files.items():
        if sent_filename in files:
            test_url = base + d + sent_filename
            try:
                vr = ctx.client.get(test_url)
                if vr.status_code == 200 and (vr.content == expected_content if strict else len(vr.content) > 0):
                    return test_url, sent_filename
            except Exception:
                pass

    # 4. Blind probing dengan nama yang dikirim
    if action_url:
        parsed_action = urlparse(action_url)
        action_dir = "/".join(parsed_action.path.split("/")[:-1]) + "/"
    else:
        action_dir = "/"
    possible_dirs = [action_dir, "/uploads/", "/files/", "/doc/",
                     "/media/", "/images/", "/assets/", "/gallery/", "/uploads/gallery/"]
    seen = set()
    for d in possible_dirs:
        if d in seen:
            continue
        seen.add(d)
        test_url = base + d + sent_filename
        try:
            vr = ctx.client.get(test_url)
            if vr.status_code == 200 and (vr.content == expected_content if strict else len(vr.content) > 0):
                return test_url, sent_filename
        except Exception:
            pass

    return None, None


class S6Control(BaseStage):
    @property
    def name(self) -> str:
        return "Tahap 6 - Kontrol Upload"

    def can_run(self, ctx: ScanContext) -> bool:
        return not ctx.aborted and ctx.gates.get("G-C") == True

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Mencoba upload kontrol...")

        form = ctx.active_form
        action_url = form["action_url"]
        field_name = form["file_fields"][0]
        data_fields = form.get("data_fields", {})

        token = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
        sent_filename = f"ctrl_{token}.jpg"
        control_content = jpeg_bytes()

        if form.get("array_field") or field_name.endswith("[]"):
            dummy_name = f"dummy_{token}.jpg"
            files = [
                (field_name, (dummy_name, jpeg_bytes(), "image/jpeg")),
                (field_name, (sent_filename, control_content, "image/jpeg")),
            ]
        else:
            files = {field_name: (sent_filename, control_content, "image/jpeg")}
        ajax_headers = {"X-Requested-With": "XMLHttpRequest"}

        pages = listing_pages(ctx, form)
        before = snapshot_files(ctx, pages)

        try:
            polite_delay(0.3, 1.0)
            res = ctx.client.post(action_url, files=files, data=data_fields, headers=ajax_headers)
            record_status(ctx, res.status_code)

            stored_url, stored_filename = locate_stored_file(
                ctx, res, sent_filename, control_content,
                action_url=action_url, strict=True,
                before_snapshot=before, pages=pages
            )

            if stored_url:
                print(f"      [v] File kontrol ditemukan di: {stored_url}")
                ctx.gates["raw_store"] = True
                print("      [v] RAW STORE: md5 cocok (disimpan apa adanya)")

                ctx.gates["stored_name"] = stored_filename
                ctx.gates["stored_url"] = stored_url

                if stored_filename == sent_filename:
                    ctx.gates["G-A"] = True
                    ctx.gates["G-B"] = False
                    print("      [v] G-A LOLOS: Nama file dipertahankan.")
                else:
                    ctx.gates["G-A"] = False
                    ctx.gates["G-B"] = True
                    print(f"      [!] G-B TERDETEKSI: Server me-rename file menjadi '{stored_filename}'")

                ctx.verdict = "GO"
            else:
                # P5-15: deteksi re-encode
                reencode_url = None
                for c in re.findall(r"""["']?([\w\-/\.%]*""" + re.escape(sent_filename) + r""")["']?""", res.text):
                    cand = c if c.startswith("http") else str(ctx.target.base_url).rstrip("/") + "/" + c.lstrip("/")
                    try:
                        vr = ctx.client.get(cand)
                        if vr.status_code == 200 and len(vr.content) > 0 and vr.content != control_content:
                            reencode_url = cand
                            break
                    except Exception:
                        pass

                if reencode_url:
                    ctx.gates["raw_store"] = False
                    print(f"      [!] RE-ENCODE: {reencode_url} (md5 beda)")
                    ctx.verdict = "UPLOAD_OK_NO_EXEC"
                    ctx.evidence.append(f"Re-encode: {reencode_url} (md5 mismatch)")
                    ctx.aborted = True
                    return

                print("      [X] Gagal menemukan file kontrol. Kemungkinan ditolak server.")
                ctx.verdict = "NO-GO"
                ctx.evidence.append("Kontrol upload tidak ditemukan di server")
                ctx.aborted = True

        except Exception as e:
            print(f"      [!] Error saat kontrol upload: {e}")
            ctx.aborted = True