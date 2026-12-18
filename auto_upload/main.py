# main.py
import typer
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
import httpx
import os
from core.http import get_advanced_client # <-- Tambahin ini
from urllib.parse import urlparse
from config.schema import load_config, TargetConfig
from core.context import ScanContext
from modes.scan import run_scan

app = typer.Typer(help="Tool Auto Upload & Security Scanner")

def exit_for(verdict: str):
    if verdict in ("RCE", "GO"):
        raise typer.Exit(0)
    elif verdict in ("NO-GO", "UPLOAD_OK_NO_EXEC"):
        raise typer.Exit(1)
    else:
        raise typer.Exit(2)
    
@app.command()
def start(
    target_name: str = typer.Argument(None, help="Nama target di sites.yaml (opsional)"),
    persist: bool = typer.Option(False, "--persist", help="Tulis loader + engine (engine = payload user kalau ada) setelah RCE"),
    via_shell: bool = typer.Option(False, "--via-shell", help="Tulis loader/engine lewat channel perintah, bukan lewat form"),
    htaccess: bool = typer.Option(False, "--htaccess", help="Izinkan Tahap 9 mencoba .htaccess AddType (berisiko, default mati)"),
):
    
    # ─── MODE 1: PAKAI YAML (Kalau lo ketik: py main.py dvwa_local) ───
    if target_name:
        try:
            config = load_config()
            if target_name not in config.targets:
                typer.secho(f"❌ Target '{target_name}' tidak ada di sites.yaml", fg=typer.colors.RED)
                raise typer.Exit(1)
                
            target = config.targets[target_name]
            client = get_advanced_client(
                base_url=target.base_url, # <-- Harus target.base_url
                custom_headers=target.headers
            )
            ctx = ScanContext(target=target, client=client)
            ctx.persist_mode = persist
            ctx.via_shell = via_shell
            ctx.htaccess_mode = htaccess
            run_scan(ctx)
            exit_for(ctx.verdict) # <-- Pakai helper
        except typer.Exit:
            raise # P2-7: Biarkan exit yang sengaja dibuat, jangan ditangkap ulang
        except Exception as e:
            typer.secho(f"❌ Error: {e}", fg=typer.colors.RED)
            raise typer.Exit(1)

    # ─── MODE 2: INTERAKTIF (Kalau lo cuma ketik: py main.py) ───
    typer.secho("\n=== Mode Interaktif ===", fg=typer.colors.CYAN, bold=True)
    typer.secho("Masukkan informasi target website lo:\n", fg=typer.colors.CYAN)

    login_url = typer.prompt("URL Login (contoh: https://domain.com/login)")
    
    # Ambil base_url otomatis dari login_url
    parsed = urlparse(login_url)
    base_url = f"{parsed.scheme}://{parsed.netloc}"
    
    username = typer.prompt("Username")
    password = typer.prompt("Password", hide_input=True)
    
    # Pastikan folder mock_uploads ada
    os.makedirs("mock_uploads", exist_ok=True)
    
    # Ganti prompt jadi "Nama File", default-nya kosong (Enter langsung)
    file_name_input = typer.prompt("Nama File (.php) [kosongkan untuk test bawaan]", default="").strip()

    local_file_path = None
    if file_name_input:
        # Cek di folder mock_uploads dulu
        target_path = os.path.join("mock_uploads", file_name_input)
        
        if os.path.exists(target_path):
            local_file_path = target_path
        elif os.path.exists(file_name_input): # Kalau user ngetik path lengkap
            local_file_path = file_name_input
        else:
            typer.secho(f"\n❌ File '{file_name_input}' tidak ditemukan di folder 'mock_uploads/' atau path yang lo ketik!", fg=typer.colors.RED)
            raise typer.Exit(1)

    # Susun config secara dinamis (tanpa perlu YAML)
    target = TargetConfig(
        name="Interactive Target",
        base_url=base_url,
        login_url=login_url,
        username=username,
        password_env="DYNAMIC_PWD", 
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"}
    )
    
    # Suntikkan password langsung ke environment sementara
    os.environ["DYNAMIC_PWD"] = password

    # Gunakan klien HTTP tingkat lanjut (Rotasi UA, Auto-Retry, Bypass SSL)
    client = get_advanced_client(
        base_url=base_url, 
        custom_headers=target.headers
    )
    
    ctx = ScanContext(target=target, client=client)
    ctx.local_file_path = local_file_path
    ctx.persist_mode = persist
    ctx.via_shell = via_shell
    ctx.htaccess_mode = htaccess

    typer.secho(f"\n[*] Memulai scan ke {base_url}...\n", fg=typer.colors.GREEN)
    run_scan(ctx)
    
    exit_for(ctx.verdict)

if __name__ == "__main__":
    app()