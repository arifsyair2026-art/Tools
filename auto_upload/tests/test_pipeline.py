# tests/test_pipeline.py

def test_happy_path_is_rce(run_pipeline_on_mock):
    from tests.fixtures.mock_server import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.verdict == "RCE"
    assert any("1337" in e for e in ctx.evidence)

def test_login_false_positive(run_pipeline_on_mock):
    from tests.fixtures.mock_server import app
    ctx = run_pipeline_on_mock(app, username="wrong", password="wrong")
    assert ctx.verdict in ["NO-GO", "INCONCLUSIVE", "AUTH_FAILED"]

def test_429_is_blocked(run_pipeline_on_mock):
    from tests.fixtures.mock_429 import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.verdict == "BLOCKED"

def test_403_brute_is_blocked(run_pipeline_on_mock):
    from tests.fixtures.mock_403_brute import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.verdict == "BLOCKED"

def test_reencode_detected(run_pipeline_on_mock):
    from tests.fixtures.mock_reencode import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.gates.get("raw_store") is False
    assert ctx.verdict == "UPLOAD_OK_NO_EXEC"


def test_delete_after_is_rce_then_deleted(run_pipeline_on_mock):
    from tests.fixtures.mock_delete_after import app
    ctx = run_pipeline_on_mock(app, rce_recheck_wait=5)
    assert ctx.verdict == "RCE_THEN_DELETED"

def test_persist_loader_and_engine(run_pipeline_on_mock):
    from tests.fixtures.mock_persist import app
    ctx = run_pipeline_on_mock(app, persist=True, rce_recheck_wait=0)
    assert ctx.verdict in ("RCE", "RCE_THEN_DELETED"), f"verdict={ctx.verdict}"
    assert "persist" in ctx.phpinfo, f"phpinfo keys={list(ctx.phpinfo.keys())}"
    p = ctx.phpinfo["persist"]
    assert p["loader_url"]
    assert p["engine_url"]
    assert p["loader_key"]

def test_exec_map_php_vs_phtml(run_pipeline_on_mock):
    from tests.fixtures.mock_exec_map import app
    ctx = run_pipeline_on_mock(app)
    em = ctx.phpinfo.get("exec_map", {})
    assert em.get(".php") == "EXEC"
    assert em.get(".phtml") == "SOURCE"
    assert ctx.verdict == "RCE"

def test_drill_link_up_php(run_pipeline_on_mock):
    from tests.fixtures.mock_drill_up import app
    ctx = run_pipeline_on_mock(app)
    assert any("up.php" in f["action_url"] for f in ctx.upload_forms)

def test_out_of_form_file_input(run_pipeline_on_mock):
    from tests.fixtures.mock_out_of_form import app
    ctx = run_pipeline_on_mock(app)
    assert any(f["file_fields"][0] == "file" for f in ctx.upload_forms)

def test_array_field_upload(run_pipeline_on_mock):
    from tests.fixtures.mock_array_field import app
    ctx = run_pipeline_on_mock(app)
    assert any(f.get("array_field") for f in ctx.upload_forms)
    assert ctx.verdict == "RCE"

def test_bisect_delete_pattern(run_pipeline_on_mock, tmp_path):
    from tests.fixtures.mock_delete_pattern import app

    payload = b"A" * 650 + b"scandir" + b"B" * (800 - 650 - 7)
    p = tmp_path / "payload.php"
    p.write_bytes(payload)

    ctx = run_pipeline_on_mock(
        app,
        rce_recheck_wait=2,
        bisect_wait=3,
        local_file_path=str(p)
    )
    assert ctx.verdict == "RCE_THEN_DELETED"
    b = ctx.phpinfo.get("bisect", {})
    assert 6 in b.get("missing_indices", [])
    assert b.get("snippets", {}).get(6, "")


def test_mime_gate_is_rce(run_pipeline_on_mock):
    from tests.fixtures.mock_mime_gate import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.gates.get("G-MIME") is True
    assert ctx.gates.get("G-B") is True
    assert ctx.phpinfo.get("exec_map", {}).get(".php") == "EXEC"
    assert ctx.verdict == "RCE"


def test_static_php_is_not_rce(run_pipeline_on_mock):
    from tests.fixtures.mock_static_php import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.verdict == "UPLOAD_OK_NO_EXEC"

def test_wall_no_false_dirs(run_pipeline_on_mock):
    from tests.fixtures.mock_wall import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.phpinfo.get("js_wall") is True
    dirs = ctx.phpinfo.get("dirs", {})
    assert all(v != 200 for v in dirs.values())
    assert ctx.verdict in ("AUTH_FAILED", "BLOCKED_WALL")


def test_login_form_action_resolved(run_pipeline_on_mock):
    from tests.fixtures.mock_login_action import app
    ctx = run_pipeline_on_mock(app, login_path="/admin")
    assert ctx.is_authenticated is True
    assert "Login?Ac=Admin" in (ctx.phpinfo.get("login_action") or "")


def test_auth_failed_stops_bypass(run_pipeline_on_mock):
    from tests.fixtures.mock_wall import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.verdict in ("AUTH_FAILED", "BLOCKED_WALL")
    bypass = ctx.phpinfo.get("bypass") or {}
    assert not bypass.get("tried")

def test_wall_rearm_blocks_after_resolve_fail(run_pipeline_on_mock):
    from tests.fixtures.mock_wall_rearm import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.verdict == "BLOCKED_WALL"
    assert ctx.phpinfo.get("js_wall") is True

def test_browser_wall_login_ok(run_pipeline_on_mock):
    from tests.fixtures.mock_wall_browser import app
    ctx = run_pipeline_on_mock(
        app,
        login_path="/login",
        browser_result={
            "status": "ok",
            "cookies": {"auth": "1"},
            "user_agent": "Mozilla/5.0 Test",
            "final_url": "__BASE__/dashboard",
        },
    )
    assert ctx.phpinfo.get("js_wall") is True
    assert ctx.is_authenticated is True
    assert (ctx.panel_url or "").endswith("/dashboard")


def test_looks_uploader_wall_not_matched():
    from stages.s9_bypass import _looks_uploader
    wall = (
        '<html><head><title>One moment, please...</title></head>'
        '<body>wssplashchk <a href="/kcfinder/browse.php">/kcfinder/browse.php</a>'
        '</body></html>'
    )
    assert _looks_uploader(wall) is False


def test_bypass_include_b2(run_pipeline_on_mock):
    from tests.fixtures.mock_bypass_include import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.verdict == "RCE", f"verdict={ctx.verdict} ev={ctx.evidence}"
    hits = ctx.phpinfo.get("bypass", {}).get("hits", [])
    assert any(h.get("label", "").startswith("B2") for h in hits), hits

def test_auth_failed_zero_orphan_requests(run_pipeline_on_mock):
    from tests.fixtures import mock_wall
    mock_wall.HITS.clear()
    ctx = run_pipeline_on_mock(mock_wall.app)
    assert ctx.verdict in ("AUTH_FAILED", "BLOCKED_WALL")

    forbidden_prefixes = [
        "admin/upload.php", "admin/uploader.php", "admin/up.php",
        "admin/filemanager.php", "admin/media.php", "admin/import.php",
        "admin/ajax_upload.php", "admin/uploadify.php", "admin/upload_image.php",
        "admin/uploadfile.php", "admin/image_upload.php",
        "elfinder/connector.php", "kcfinder/browse.php",
        "kcfinder/upload.php", "ckeditor/upload.php",
    ]
    hits_after_auth_fail = []
    for path, count in mock_wall.HITS.items():
        low = path.lower().lstrip("/")
        if any(low.startswith(pref) for pref in forbidden_prefixes):
            hits_after_auth_fail.append((path, count))
    assert hits_after_auth_fail == [], f"Request ke handler yatim saat auth gagal: {hits_after_auth_fail}"

def test_htaccess_b4_optin(run_pipeline_on_mock):
    from tests.fixtures.mock_htaccess_target import app
    ctx = run_pipeline_on_mock(app, htaccess=True)
    tried = (ctx.phpinfo.get("bypass") or {}).get("tried") or []
    assert any(t.get("vector") == "B4" for t in tried), f"B4 tidak dicoba: {tried}"