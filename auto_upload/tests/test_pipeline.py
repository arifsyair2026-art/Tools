# tests/test_pipeline.py

def test_happy_path_is_rce(run_pipeline_on_mock):
    from tests.fixtures.mock_server import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.verdict == "RCE"
    assert any("1337" in e for e in ctx.evidence)

def test_login_false_positive(run_pipeline_on_mock):
    from tests.fixtures.mock_server import app
    ctx = run_pipeline_on_mock(app, username="wrong", password="wrong")
    assert ctx.verdict in ["NO-GO", "INCONCLUSIVE"]

def test_429_is_blocked(run_pipeline_on_mock):
    from tests.fixtures.mock_429 import app
    ctx = run_pipeline_on_mock(app)
    assert ctx.verdict == "BLOCKED"