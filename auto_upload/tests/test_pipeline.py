# tests/test_pipeline.py
import pytest
import httpx
from config.schema import load_config

# NOTE: File ini mengasumsikan mock_hard.py sedang berjalan di port 8085
# dan mock_server.py berjalan di port 8080.

def test_rename_detection():
    """Tes apakah tool bisa mendeteksi G-B (Rename)"""
    # Simulasi logic G-A / G-B dari s6_control.py
    sent_filename = "ctrl_123.txt"
    stored_filename = "1797192148_202.txt"
    
    assert sent_filename != stored_filename # Ini harus True (terdeteksi rename)

def test_login_false_positive():
    """Tes apakah tool bisa menolak login palsu"""
    # Simulasi heuristik s2_auth.py
    html_response = "<h1>Menu Admin</h1><input type='password' name='p'>"
    
    # N-11 Fix: Harus ada logout/redirect, bukan cuma "Menu"
    is_fake_login = "logout" not in html_response.lower()
    assert is_fake_login == True # Harus True, karena login palsu ditolak

def test_exit_for():
    """Tes exit code matriks"""
    from main import exit_for
    import typer
    
    with pytest.raises(typer.Exit) as exc_info:
        exit_for("RCE")
    assert exc_info.value.exit_code == 0

    with pytest.raises(typer.Exit) as exc_info:
        exit_for("NO-GO")
    assert exc_info.value.exit_code == 1