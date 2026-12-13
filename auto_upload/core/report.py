# core/report.py
import os
import json
from datetime import datetime
from core.context import ScanContext

def generate_report(ctx: ScanContext):
    # 1. TAMPILAN TERMINAL (Verdict-First)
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
    else:
        print("\n  ❓ Verdict belum bisa ditentukan (INCONCLUSIVE).")

    # 2. SIMPAN KE JSON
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
        "evidence": ctx.evidence
    }

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=4, ensure_ascii=False)

    print(f"\n  📄 Report lengkap: {filename}")
    print("═" * 65 + "\n")