# tests/conftest.py
import socket
import threading
import os
import shutil
import pytest
from werkzeug.serving import make_server
from core.http import get_advanced_client
from core.context import ScanContext
from config.schema import TargetConfig
from modes.scan import run_scan
import core.browser

def _free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p

@pytest.fixture
def run_pipeline_on_mock(monkeypatch):
    browser_state = {
        "result": {
            "cookies": {}, "user_agent": "", "status": "no-form", "final_url": ""
        }
    }

    def _fake_solve(*a, **k):
        return dict(browser_state["result"])

    monkeypatch.setattr(core.browser, "solve_js_wall", _fake_solve)

    def _run(flask_app, username="admin", password="password", persist=False,
             rce_recheck_wait=None, bisect_wait=None, local_file_path=None,
             login_path="/login", via_shell=False, htaccess=False,
             browser_result=None):
        os.environ["RCE_RECHECK_WAIT"] = str(0 if rce_recheck_wait is None else rce_recheck_wait)
        os.environ["BISECT_WAIT"] = str(0 if bisect_wait is None else bisect_wait)
        os.environ["POLITE_DELAY"] = "0"

        removed_dirs = []
        for d in os.listdir("."):
            if d.startswith("mock_") and (d.endswith("_uploads") or d.endswith("_gallery")
                                          or d.endswith("_team")) and os.path.isdir(d):
                removed_dirs.append(d)
                shutil.rmtree(d, ignore_errors=True)
        for d in removed_dirs:
            os.makedirs(d, exist_ok=True)

        # P7-11: pastikan UPLOAD_DIR milik fixture yang dipakai benar-benar ada.
        # Tanpa ini, tes kedua yang memakai app yang sama gagal save() karena
        # direktori modul-level-nya sudah dihapus teardown tes sebelumnya.
        import sys as _sys
        _mod = _sys.modules.get(getattr(flask_app, "__module__", ""), None)
        _ud = getattr(_mod, "UPLOAD_DIR", None)
        if _ud:
            os.makedirs(_ud, exist_ok=True)

        port = _free_port()
        srv = make_server("127.0.0.1", port, flask_app)
        threading.Thread(target=srv.serve_forever, daemon=True).start()

        base = f"http://127.0.0.1:{port}"

        if browser_result is not None:
            br = dict(browser_result)
            fu = br.get("final_url") or ""
            if fu.startswith("__BASE__"):
                br["final_url"] = base + fu.replace("__BASE__", "")
            browser_state["result"] = br
        else:
            browser_state["result"] = {
                "cookies": {}, "user_agent": "",
                "status": "no-form", "final_url": ""
            }

        t = TargetConfig(
            name="case", base_url=base, login_url=base + login_path,
            username=username, password_env="DYNAMIC_PWD"
        )
        os.environ["DYNAMIC_PWD"] = password
        ctx = ScanContext(target=t, client=get_advanced_client(base_url=base))
        ctx.persist_mode = persist
        ctx.local_file_path = local_file_path
        ctx.via_shell = via_shell
        ctx.htaccess_mode = htaccess

        run_scan(ctx)
        srv.shutdown()
        return ctx

    yield _run

    for d in os.listdir("."):
        if d.startswith("mock_") and d.endswith("_uploads"):
            shutil.rmtree(d, ignore_errors=True)