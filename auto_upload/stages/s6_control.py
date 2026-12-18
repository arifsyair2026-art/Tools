# stages/s6_control.py
import os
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
    """Cari URL file tersimpan: response, listing diff, autoindex, blind probing.

    strict=True  -> isi file harus IDENTIK dengan yang dikirim (bukti raw store).
    strict=False -> untuk file yang DIEKSEKUSI server (loader, chunk): isinya
                    berubah atau 0 byte, jadi yang dicari hanya keberadaan.
                    Kandidat yang isinya identik tetap diprioritaskan, supaya
                    file lain yang kebetulan baru (mis. probe lain) tidak
                    terpilih sebagai "file kita".
    """
    # P7-1/2/3: satu daftar kandidat, satu loop penilai
    base = str(ctx.target.base_url).rstrip("/")
    cap = 60
    used = 0

    candidates = []

    def _push(c):
        if c and c not in candidates:
            candidates.append(c)

    # 1. Nama persis di response, lalu kandidat umum
    for c in re.findall(r"""["']?([\w\-/\.%]*""" + re.escape(sent_filename) + r""")["']?""", res.text):
        _push(c)
    for c in re.findall(r"""["']?([\w\-/\.%]+\.(?:txt|php\d?|phtml|phar|jpg|jpeg|png|gif|inc|shtml))["']?""", res.text):
        _push(c)

    if before_snapshot is not None:
        candidates = [c for c in candidates
                      if c.rsplit("/", 1)[-1] not in before_snapshot]

    # 2. Listing diff (response 302 tanpa URL / rename uniqid)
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
        # P7-3: nama berekstensi SAMA diuji lebih dulu; file baru lain dengan
        # ekstensi berbeda sering milik probe lain, bukan milik kita.
        sent_ext = os.path.splitext(sent_filename)[1].lower()
        ordered = ([n for n in new_files if sent_ext and n.lower().endswith(sent_ext)]
                   + [n for n in new_files
                      if not (sent_ext and n.lower().endswith(sent_ext))])
        for name in ordered:
            # P8-5: batasi 5 direktori teratas per nama. Tanpa batas ini, daftar
            # kandidat dipenuhi (nama x 9 dir) dan cap habis sebelum nama yang
            # benar sempat diuji -> file yang SUDAH tertulis dilaporkan hilang.
            for i, d in enumerate(dirs):
                if i >= 5:
                    break
                _push(base + d + name)

    # 3. Autoindex
    for d, files in (ctx.phpinfo.get("autoindex_files") or {}).items():
        if sent_filename in files:
            _push(base + d + sent_filename)

    # 4. Blind probing dengan nama yang dikirim
    if action_url:
        parsed_action = urlparse(action_url)
        action_dir = "/".join(parsed_action.path.split("/")[:-1]) + "/"
    else:
        action_dir = "/"
    for d in [action_dir, "/uploads/", "/files/", "/doc/",
              "/media/", "/images/", "/assets/", "/gallery/", "/uploads/gallery/"]:
        _push(base + d + sent_filename)

    # P7-4: buang kandidat yang SUDAH tercatat sebagai artefak scan ini
    # (probe s5/s6/s7). Tanpa ini, loader bisa "menemukan" probe .php milik
    # s7 karena keduanya sama-sama 200 dengan isi yang tidak identik.
    known = set()
    for a in getattr(ctx, "attempts", []) or []:
        u = a.get("url") or ""
        if u.startswith("http"):
            known.add(u)
    if known:
        candidates = [c for c in candidates
                      if (c if c.startswith("http") else base + "/" + c.lstrip("/")) not in known]

    # P7-3: kandidat berekstensi sama diprioritaskan di SEMUA sumber
    sent_ext = os.path.splitext(sent_filename)[1].lower()
    if sent_ext:
        same = [c for c in candidates if c.rsplit("/", 1)[-1].lower().endswith(sent_ext)]
        other = [c for c in candidates if c not in same]
        candidates = same + other

    # P8-5: isi identik SAJA tidak cukup. Banyak file kita sendiri berisi byte
    # yang sama (probe 7*191), jadi pencocokan isi bisa mengembalikan file LAIN
    # dari scan yang sama. Urutan penilaian:
    #   1) nama persis sama dengan yang dikirim
    #   2) isi identik
    #   3) (strict=False) nama berawalan stem yang dikirim, lalu apa pun yang 200
    def _norm(c):
        return c if c.startswith("http") else base + "/" + c.lstrip("/")

    def _get(u):
        nonlocal used
        if used >= cap:
            return None
        used += 1
        try:
            return ctx.client.get(u)
        except Exception:
            return None

    exact = [c for c in candidates if c.rsplit("/", 1)[-1] == sent_filename]
    mismatch = None

    # Pass 1: nama PERSIS seperti yang dikirim. Kalau kandidat ini ada, dialah
    # jawabannya; pencocokan isi tidak dipakai karena banyak file kita sendiri
    # berisi byte yang sama (probe 7*191) -> file lain bisa terpilih.
    for cand in exact:
        res1 = _get(_norm(cand))
        if res1 is None or res1.status_code != 200:
            continue
        if expected_content is None or res1.content == expected_content:
            return _norm(cand), sent_filename
        if mismatch is None:
            mismatch = _norm(cand)          # nama benar, byte beda = re-encode

    if exact and mismatch:
        if strict:
            # nama benar, byte beda -> kandidat re-encode; pemanggil memutuskan
            ctx.phpinfo["reencode_url"] = mismatch
            return None, None
        # strict=False: nama persis MENANG atas file lain yang isinya kebetulan
        # sama (probe 7*191 milik tahap sebelumnya)
        return mismatch, mismatch.rsplit("/", 1)[-1]

    # Pass 2: isi identik (dipakai untuk server yang me-rename, mis. uniqid)
    if expected_content is not None:
        for cand in candidates:
            if cand in exact:
                continue
            res2 = _get(_norm(cand))
            if res2 is not None and res2.status_code == 200 and res2.content == expected_content:
                return _norm(cand), cand.rsplit("/", 1)[-1]

    # Pass 3 (strict=False): nama berawalan stem, lalu apa pun yang 200
    if not strict:
        if mismatch:
            return mismatch, mismatch.rsplit("/", 1)[-1]
        stem = os.path.splitext(sent_filename)[0]
        for cand in candidates:
            name = cand.rsplit("/", 1)[-1]
            if not name.startswith(stem):
                continue
            res3 = _get(_norm(cand))
            if res3 is not None and res3.status_code == 200:
                return _norm(cand), name
        for cand in candidates:
            res4 = _get(_norm(cand))
            if res4 is not None and res4.status_code == 200:
                return _norm(cand), cand.rsplit("/", 1)[-1]

    return None, None

    if not strict:
        stem = os.path.splitext(sent_filename)[0]
        for cand in candidates:
            name = cand.rsplit("/", 1)[-1]
            if not name.startswith(stem):
                continue
            res3 = _get(_norm(cand))
            if res3 is not None and res3.status_code == 200:
                return _norm(cand), name
        for cand in candidates:
            res4 = _get(_norm(cand))
            if res4 is not None and res4.status_code == 200:
                return _norm(cand), cand.rsplit("/", 1)[-1]

    return None, None

class S6Control(BaseStage):
    @property
    def name(self) -> str:
        return "Tahap 6 - Kontrol Upload"

    def can_run(self, ctx: ScanContext) -> bool:
        return not ctx.aborted and ctx.gates.get("G-C") == True

    def run(self, ctx: ScanContext) -> None:
        """P8-4: coba SEMUA form yang lolos G-C, bukan hanya form pertama."""
        print(f"  [{self.name}] Mencoba upload kontrol...")

        forms = list(ctx.usable_forms) or ([ctx.active_form] if ctx.active_form else [])
        if not forms:
            print("      [!] Tidak ada form layak dari Tahap 5.")
            ctx.verdict = "NO-GO"
            ctx.aborted = True
            return

        for i, form in enumerate(forms[:5]):
            if ctx.aborted:
                return
            print(f"      -> Kontrol pada form #{i + 1} ({form['action_url']})")
            status = self._try_form(ctx, form)
            if status == "raw":
                ctx.active_form = form
                ctx.verdict = "GO"
                print("      [v] Kontrol berhasil pada form ini.")
                return
            if status == "reencode":
                # P8-4: re-encode = bukti kuat, jangan ditimpa jadi GO
                ctx.active_form = form
                ctx.verdict = "UPLOAD_OK_NO_EXEC"
                ctx.aborted = True
                print("      [!] Kontrol tersimpan tapi di-re-encode. Berhenti di sini.")
                return
            print("      [!] Form ini tidak bisa dipakai. Coba form berikutnya...")

        print("      [X] Semua form gagal pada uji kontrol.")
        ctx.verdict = "NO-GO"
        ctx.evidence.append("Kontrol upload tidak ditemukan di server (semua form)")
        ctx.aborted = True

    def _try_form(self, ctx: ScanContext, form):
        """Kembalikan "raw" | "reencode" | None."""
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
                ctx.gates["stored_name"] = stored_filename
                ctx.gates["stored_url"] = stored_url
                ctx.attempts.append({                       # P7-4: artefak kontrol
                    "kind": "control",
                    "filename": stored_filename,
                    "posted_to": action_url,
                    "url": stored_url,
                    "marker": "control-jpeg",
                    "status": res.status_code,
                })

                if stored_filename == sent_filename:
                    ctx.gates["G-A"] = True
                    ctx.gates["G-B"] = False
                    print("      [v] G-A LOLOS: Nama file dipertahankan.")
                else:
                    ctx.gates["G-A"] = False
                    ctx.gates["G-B"] = True
                    print(f"      [!] G-B TERDETEKSI: Server me-rename file menjadi '{stored_filename}'")
                return "raw" 

            # P5-15: deteksi re-encode (helper sudah menandai kandidatnya)
            flagged = ctx.phpinfo.pop("reencode_url", None)
            if flagged:
                ctx.gates["raw_store"] = False
                print(f"      [!] RE-ENCODE: {flagged} (byte beda dari yang dikirim)")
                ctx.gates["stored_url"] = flagged
                ctx.attempts.append({
                    "kind": "control",
                    "filename": flagged.rsplit("/", 1)[-1],
                    "posted_to": action_url,
                    "url": flagged,
                    "marker": "control-reencoded",
                    "status": 200,
                })
                ctx.evidence.append(f"Re-encode: {flagged} (md5 mismatch)")
                return "reencode"

            for c in re.findall(r"""["']?([\w\-/\.%]*""" + re.escape(sent_filename) + r""")["']?""", res.text):
                cand = c if c.startswith("http") else str(ctx.target.base_url).rstrip("/") + "/" + c.lstrip("/")
                try:
                    vr = ctx.client.get(cand)
                    if vr.status_code == 200 and len(vr.content) > 0 and vr.content != control_content:
                        ctx.gates["raw_store"] = False
                        print(f"      [!] RE-ENCODE: {cand} (md5 beda)")
                        ctx.gates["stored_url"] = cand
                        ctx.attempts.append({
                            "kind": "control",
                            "filename": cand.rsplit("/", 1)[-1],
                            "posted_to": action_url,
                            "url": cand,
                            "marker": "control-reencoded",
                            "status": vr.status_code,
                        })
                        ctx.evidence.append(f"Re-encode: {cand} (md5 mismatch)")
                        return "reencode" 
                except Exception:
                    pass

            print("      [X] File kontrol tidak ditemukan pada form ini.")
            return None

        except Exception as e:
            print(f"      [!] Error saat kontrol upload: {e}")
            return None
