def test_persist_on_mime_gate(run_pipeline_on_mock):
    """T-47 (PERBAIKAN #7): --persist di target rename + MIME-gate harus hidup.

    Sebelum #7: engine ditulis server sebagai <uniqid>.jpg, s10 hanya mencari
    nama yang DIKIRIM -> 404 x5 -> "Engine tidak tertulis" -> persist batal.
    """
    from tests.fixtures.mock_mime_gate_persist import app
    ctx = run_pipeline_on_mock(app, persist=True, rce_recheck_wait=0)
    p = ctx.phpinfo.get("persist")
    assert p, f"persist kosong; verdict={ctx.verdict} ev={ctx.evidence}"
    assert p["engine_url"], "engine tidak ditemukan"
    assert p["loader_url"], "loader tidak ditemukan"
    assert p["loader_key"], "key loader kosong"
    assert any("PERSIST" in e for e in ctx.evidence), f"output loader tidak terbukti: {ctx.evidence}"
