"""Uji P8-1 .. P8-3 (PERBAIKAN #8).

P8-1  engine persist diambil dari payload user (ctx.local_file_path)
P8-2  Tahap 9 jadi ladder nyata: double-ext, include, handler yatim, .htaccess
P8-3  loader + engine ditulis lewat channel perintah (--via-shell)
P8-4  semua form layak dicoba (mock_two_forms -> RCE, bukan NO-GO)
"""


def test_p8_engine_from_user_payload(run_pipeline_on_mock, tmp_path):
    """Engine yang dikirim = isi payload user, bukan konstanta bawaan."""
    from tests.fixtures.mock_mime_gate_persist import app

    payload = b'<?php echo "PAYLOAD-USER-" . 6*7; ?>'
    p = tmp_path / "file_manager.php"
    p.write_bytes(payload)

    ctx = run_pipeline_on_mock(app, persist=True, rce_recheck_wait=0,
                               local_file_path=str(p))
    info = ctx.phpinfo.get("persist")
    assert info, f"persist kosong; verdict={ctx.verdict} ev={ctx.evidence}"
    assert info["engine_source"] == "user", info
    assert info["engine_size"] == len(payload), info
    assert info["via"] == "form", info


def test_p8_multi_form_not_first_only(run_pipeline_on_mock):
    """Form pertama selalu menolak; form kedua harus tetap dicoba."""
    from tests.fixtures.mock_two_forms import app
    ctx = run_pipeline_on_mock(app)
    assert len(ctx.usable_forms) >= 1, f"tidak ada form layak: {ctx.evidence}"
    assert any("team.php" in f["action_url"] for f in ctx.usable_forms), \
        [f["action_url"] for f in ctx.usable_forms]
    assert ctx.verdict == "RCE", f"verdict={ctx.verdict} ev={ctx.evidence}"


def test_p8_double_ext_bypass(run_pipeline_on_mock):
    """.php disajikan source; ladder B1 harus menemukan .php.jpg yang eksekusi."""
    from tests.fixtures.mock_bypass_ext import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.verdict == "RCE", f"verdict={ctx.verdict} ev={ctx.evidence}"
    hits = ctx.phpinfo.get("bypass", {}).get("hits", [])
    assert hits and hits[0]["label"].startswith("B1"), hits
    assert "1337" in ctx.evidence[-1]


def test_p8_orphan_handler(run_pipeline_on_mock):
    """Form resmi menolak .php; handler yatim /admin/uploader.php harus ditemukan."""
    from tests.fixtures.mock_orphan_handler import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.verdict == "RCE", f"verdict={ctx.verdict} ev={ctx.evidence}"
    hits = ctx.phpinfo.get("bypass", {}).get("hits", [])
    assert any(h["label"].startswith("B3") for h in hits), hits


def test_p8_via_shell_writes_implant(run_pipeline_on_mock, tmp_path):
    """Loader + engine ditulis lewat channel perintah, bukan lewat form."""
    from tests.fixtures.mock_shell_channel import app

    payload = b'<?php echo "SHELL-WRITTEN-" . 7*7; ?>'
    p = tmp_path / "implant.php"
    p.write_bytes(payload)

    ctx = run_pipeline_on_mock(app, persist=True, rce_recheck_wait=0,
                               local_file_path=str(p), via_shell=True)
    info = ctx.phpinfo.get("persist")
    assert info, f"persist kosong; verdict={ctx.verdict} ev={ctx.evidence}"
    assert info["via"] == "shell", info
    assert info["engine_source"] == "user", info
    assert info["engine_size"] == len(payload), info
