# tests/conftest.py
import socket
import threading
import os
import pytest
from werkzeug.serving import make_server
from core.http import get_advanced_client
from core.context import ScanContext
from config.schema import TargetConfig
from modes.scan import run_scan

def _free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p

# Gunakan decorator @pytest.fixture
@pytest.fixture
def run_pipeline_on_mock():
    def _run(flask_app, username="admin", password="password"):
        port = _free_port()
        srv = make_server("127.0.0.1", port, flask_app)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        
        base = f"http://127.0.0.1:{port}"
        t = TargetConfig(
            name="case", base_url=base, login_url=base + "/login",
            username=username, password_env="DYNAMIC_PWD"
        )
        os.environ["DYNAMIC_PWD"] = password
        ctx = ScanContext(target=t, client=get_advanced_client(base_url=base))
        
        run_scan(ctx)
        srv.shutdown()
        return ctx
    return _run