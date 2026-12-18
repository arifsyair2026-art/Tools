# modes/scan.py
from core.context import ScanContext
from core.report import generate_report

# Import semua stage
from stages.s1_recon import S1Recon
from stages.s2_auth import S2Auth
from stages.s3_permission import S3Permission
from stages.s4_form_inventory import S4FormInventory
from stages.s5_gates import S5Gates
from stages.s6_control import S6Control
from stages.s7_payload import S7Payload
from stages.s8_verify import S8Verify
from stages.s9_bypass import S9Bypass
from stages.s11_bisect import S11Bisect
from stages.s10_persist import S10Persist

# Urutan pipeline (P6-6: bisect SEBELUM persist)
PIPELINE = [
    S1Recon(), S2Auth(), S3Permission(), S4FormInventory(),
    S5Gates(), S6Control(), S7Payload(), S8Verify(), S9Bypass(),
    S11Bisect(), S10Persist(),
]

def run_scan(ctx: ScanContext) -> None:
    print(f"[*] Memulai pipeline untuk target: {ctx.target.name}")
    
    for stage in PIPELINE:
        if not stage.can_run(ctx):
            print(f"  [-] Skip: {stage.name}")
            continue
            
        try:
            stage.run(ctx)
        except Exception as e:
            print(f"  [!] Error lokal di {stage.name}: {e}")
            ctx.evidence.append(f"Error di {stage.name}: {e}")
            # Cek kalau error terjadi di s4 dan form kosong
            if stage.name.startswith("Tahap 4") and not ctx.upload_forms:
                ctx.verdict = "NO-GO"
                ctx.aborted = True
            continue
            
    generate_report(ctx)