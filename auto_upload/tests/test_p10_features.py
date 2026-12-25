# tests/test_p10_features.py
# Tes penjaga untuk PERBAIKAN #10 (lanjutan #9):
#   P10-1 tombol submit ikut dikirim
#   P10-2 UA browser menang atas custom_headers
#   P10-3 _find_uploaded_url tidak menelan aset halaman (logo)
#   P10-4 B4 .htaccess diverifikasi sampai 1337
#   P10-6 kontrol .jpg membedakan "form mati" vs "writable tapi dibatasi"
import os

import pytest


def test_p10_submit_button_sent(run_pipeline_on_mock):
    from tests.fixtures import mock_submit_required
    mock_submit_required.HITS.update({"no_save": 0, "with_save": 0})
    ctx = run_pipeline_on_mock(mock_submit_required.app)
    assert mock_submit_required.HITS["with_save"] > 0, (
        f"POST tanpa 'save' = {mock_submit_required.HITS['no_save']} "
        f"(data_fields tidak memuat tombol submit)"
    )
    assert ctx.verdict == "RCE", f"verdict={ctx.verdict} ev={ctx.evidence}"


def test_p10_control_jpg_proves_writable(run_pipeline_on_mock):
    from tests.fixtures import mock_whitelist_only
    ctx = run_pipeline_on_mock(mock_whitelist_only.app)
    assert ctx.verdict == "NO-GO", f"verdict={ctx.verdict}"
    ctrl = ctx.phpinfo.get("control_probe") or {}
    assert ctrl, "kontrol .jpg tidak dicoba/tersimpan"
    assert any("whitelist" in e.lower() for e in ctx.evidence), ctx.evidence


def test_p10_find_url_ignores_page_assets():
    from stages.s9_bypass import _find_uploaded_url

    class FakeResp:
        status_code = 200
        headers = {}
        text = (
            '<html><img src="../img/logo.png">'
            '<a href="uploads/foto-produk.jpg">x</a></html>'
        )

    class FakeClient:
        def __init__(self):
            self.calls = []

        def get(self, url, **kw):
            self.calls.append(url)

            class R:
                status_code = 200 if "logo" in url else 404

            return R()

    class T:
        base_url = "http://127.0.0.1:1"

    class Ctx:
        target = T()
        attempts = []
        panel_url = None
        client = FakeClient()

    ctx = Ctx()
    url = _find_uploaded_url(
        ctx, FakeResp(), "probeabc123.php.jpg",
        action_url="http://127.0.0.1:1/admin/upload.php",
    )
    assert url is None, f"aset halaman dianggap file tersimpan: {url}"
    assert not any("logo" in u for u in ctx.client.calls), ctx.client.calls


def test_p10_ua_from_browser_wins(monkeypatch):
    import core.browser
    from stages.s2_auth import S2Auth
    from core.context import ScanContext
    from core.http import get_advanced_client
    from config.schema import TargetConfig

    monkeypatch.setattr(
        core.browser, "solve_js_wall",
        lambda *a, **k: {
            "status": "ok",
            "cookies": {"PHPSESSID": "x"},
            "user_agent": "BrowserUA/1.0",
            "final_url": "http://127.0.0.1:1/dashboard",
        },
    )
    t = TargetConfig(
        name="t", base_url="http://127.0.0.1:1",
        login_url="http://127.0.0.1:1/admin", username="admin",
        password_env="DUMMY_PW",
        headers={"User-Agent": "YamlUA/2.0", "Accept": "text/html"},
    )
    os.environ["DUMMY_PW"] = "x"
    ctx = ScanContext(target=t, client=get_advanced_client(base_url="http://127.0.0.1:1"))
    try:
        S2Auth()._browser_login(ctx)
    except Exception:
        pass
    assert ctx.client.headers.get("User-Agent") == "BrowserUA/1.0", (
        f"UA dipakai: {ctx.client.headers.get('User-Agent')!r} "
        "(custom_headers menimpa UA browser -> wall balik)"
    )
    assert ctx.client.headers.get("Accept") == "text/html"


def test_p10_b4_verifies_htaccess(run_pipeline_on_mock):
    from tests.fixtures.mock_htaccess_target import app
    ctx = run_pipeline_on_mock(app, htaccess=True)
    tried = (ctx.phpinfo.get("bypass") or {}).get("tried") or []
    assert any(t.get("vector") == "B4" for t in tried), f"B4 tidak dicoba: {tried}"
    assert ctx.verdict == "RCE", f"B4 tidak diverifikasi: verdict={ctx.verdict} ev={ctx.evidence}"


def test_p10_looks_uploader_no_bare_filedata():
    from stages.s9_bypass import _looks_uploader
    assert _looks_uploader('<div>kirim filedata ke server</div>') is False
    assert _looks_uploader('<input type="file" name="filedata">') is True


def test_p10_renamed_control_reports_active(run_pipeline_on_mock):
    """P10-7: handler yang menamai ulang file tidak boleh dilaporkan 'tidak writable'."""
    from tests.fixtures import mock_rename_upload
    ctx = run_pipeline_on_mock(mock_rename_upload.app)
    unv = ctx.phpinfo.get("control_unverified") or {}
    assert unv, f"kontrol rename tidak terdeteksi: {ctx.phpinfo.get('control_probe')}"
    assert any("aktif" in e.lower() for e in ctx.evidence), ctx.evidence
