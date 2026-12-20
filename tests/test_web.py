from app import app


def test_web(tmp_path, monkeypatch):
    path = tmp_path / "db"
    monkeypatch.setitem(app.config, "DATABASE", str(path))
    a, b = app.test_client(), app.test_client()
    assert a.get("/health").status_code == 200
    assert a.get("/api/catalog").json
    assert (
        a.post(
            "/api/run", json={"name": "Caesar", "params": {"text": "SENSITIVE_SAMPLE"}}
        ).status_code
        == 200
    )
    assert (
        a.post("/api/run", json={"name": "Caesar", "params": {"key": "?"}}).status_code
        == 400
    )
    assert (
        a.post("/api/run", json={"name": "SHA-256", "save": False}).status_code == 200
    )
    assert a.post("/api/run", data="a").status_code == 403
    assert (
        a.post(
            "/api/run", json={}, headers={"Sec-Fetch-Site": "cross-site"}
        ).status_code
        == 403
    )
    assert b.get("/api/history").json == []
    assert b.delete("/api/history", json={"all": True}).json == []
    rows = a.get("/api/history").json
    assert len(rows) == 2 and rows[0]["status"] == "Failed"
    assert b"SENSITIVE_SAMPLE" not in path.read_bytes()
    assert len(a.delete("/api/history", json={"id": rows[0]["id"]}).json) == 1
    assert a.delete("/api/history", json={"all": True}).json == []
