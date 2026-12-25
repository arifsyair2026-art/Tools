# core/report.py
import os
import json
from datetime import datetime
from core.context import ScanContext

def _collect_artifacts(ctx: ScanContext):
    arts = []
    seen = set()
    for a in ctx.attempts:
        u = a.get("url")
        if u and u.startswith("http") and u not in seen:
            seen.add(u)
            arts.append({"url": u, "filename": a.get("filename"), "kind": a.get("kind")})
    p = ctx.phpinfo.get("persist")
    if p:
        for key in ("loader_url", "engine_url"):
            u = p.get(key)
            if u and u not in seen:
                seen.add(u)
                arts.append({"url": u, "filename": u.rsplit("/", 1)[-1], "kind": "persist"})
    return arts

def generate_report(ctx: ScanContext):
    print("\n" + "═" * 65)
    print(f"  🎯 {ctx.target.name.upper()}  ·  {ctx.verdict}")
    print("═" * 65)

    if ctx.verdict == "RCE":
        print("\n  ✅ File .php berhasil diupload DAN dieksekusi (RCE).")
        if ctx.attempts:
            attempt = ctx.attempts[-1]
            print(f"\n  📍 Lokasi file:\n     {attempt['url']}")
            print(f"\n  🔬 Bukti eksekusi (nilai terhitung):")
            print(f"     {ctx.evidence[-1] if ctx.evidence else 'Tidak ada output.'}")
    elif ctx.verdict == "RCE_THEN_DELETED":
        print("\n  ⚠️  RCE terdeteksi, TAPI file DIHAPUS oleh scanner konten setelah dieksekusi.")
        print("  💡 Gunakan mode --persist (loader bersih + engine .hex) atau bisect.")
    elif ctx.verdict == "UPLOAD_OK_NO_EXEC":
        print("\n  ⚠️  File .php berhasil diupload, TAPI tidak dieksekusi.")
        if ctx.attempts:
            print(f"\n  📍 Lokasi file:\n     {ctx.attempts[-1]['url']}")
        print("\n  💡 Coba: (a) form upload lain, (b) subdirektori lain, (c) cek .htaccess.")
    elif ctx.verdict == "NO-GO":
        print("\n  ❌ File .php tidak berhasil diupload.")
        print("  🚧 Blocker: Direktori tidak writable atau form ditolak.")
    elif ctx.verdict == "BLOCKED":
        print("\n  🛑 DIBLOKIR (WAF/IP BAN).")
        print("  ⚠️  Server mengembalikan 403/429/500 berulang kali.")
        print("  💡 Tool berhenti otomatis untuk melindungi IP lo.")
    elif ctx.verdict == "BLOCKED_WALL":
        print("\n  🧱 JS WALL / BOT CHALLENGE.")
        print("  ⚠️  Halaman tidak bisa dilewati (login gagal karena wall).")
        print("  💡 Coba manual dengan browser + UA desktop, atau naikkan budget wait.")
    elif ctx.verdict == "AUTH_FAILED":
        print("\n  🔒 LOGIN GAGAL.")
        print("  ⚠️  Tahap 3–9 tidak dijalankan karena sesi tidak terbentuk.")
    else:
        print("\n  ❓ Verdict belum bisa ditentukan (INCONCLUSIVE).")

    # exec_map
    em = ctx.phpinfo.get("exec_map")
    if em:
        print("\n  🗺️  Peta eksekusi ekstensi:")
        for ext, status in em.items():
            print(f"     {ext:8s} : {status}")

    # bisect
    b = ctx.phpinfo.get("bisect")
    if b:
        print(f"\n  ✂️  Bisect: missing={b.get('missing_indices')} of {b.get('total_chunks')}")
        for idx, snip in (b.get("snippets") or {}).items():
            print(f"       chunk {idx}: {snip[:80]!r}")

    # artefacts
    arts = _collect_artifacts(ctx)
    if arts:
        print("\n  🧹 ARTEFAK TERSISA DI TARGET (perlu dibersihkan manual):")
        for a in arts:
            print(f"     - {a['url']}  ({a['kind']})")
        print("     Perintah hapus: hapus file di atas lewat FTP/panel.")

    os.makedirs("reports", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = ctx.target.name.replace(" ", "_").lower()
    filename = f"reports/{safe_name}_{timestamp}.json"

    report_data = {
        "target": ctx.target.name,
        "base_url": ctx.target.base_url,
        "verdict": ctx.verdict,
        "gates": ctx.gates,
        "forms": ctx.upload_forms,
        "attempts": ctx.attempts,
        "evidence": ctx.evidence,
        "exec_map": ctx.phpinfo.get("exec_map"),
        "bisect": ctx.phpinfo.get("bisect"),
        "persist": ctx.phpinfo.get("persist"),
        "artifacts": arts,
        "js_wall": bool(ctx.phpinfo.get("js_wall")),
        "login_action": ctx.phpinfo.get("login_action"),
        "bypass": ctx.phpinfo.get("bypass"),
        "reason": {
            "RCE": "rce",
            "RCE_THEN_DELETED": "rce_then_deleted",
            "UPLOAD_OK_NO_EXEC": "upload_ok_no_exec",
            "NO-GO": "no_go",
            "GO": "go",
            "BLOCKED": "blocked",
            "BLOCKED_WALL": "js_wall",
            "AUTH_FAILED": "auth_failed",
            "INCONCLUSIVE": "inconclusive",
        }.get(ctx.verdict, "unknown"),
        "bypass_signal": (
            "probe" if (ctx.phpinfo.get("bypass") or {}).get("tried")
            else ("wall" if ctx.phpinfo.get("js_wall") else "none")
        ),
    }

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=4, ensure_ascii=False)

    print(f"\n  📄 Report lengkap: {filename}")
    print("═" * 65 + "\n")