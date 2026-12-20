import base64
import hashlib
import time
from contextlib import closing

import pytest

from app import app, db
from sphere.core import catalog, digests


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, "DATABASE", str(tmp_path / "history.sqlite"))
    return app.test_client()


def test_one_decode_and_file_precedence(client, monkeypatch):
    original = base64.b64decode
    calls = []
    payload = bytes(range(256)) * 1024
    encoded = base64.b64encode(payload).decode()

    def counted(value, *args, **kwargs):
        if value == encoded:
            calls.append(1)
        return original(value, *args, **kwargs)

    monkeypatch.setattr(base64, "b64decode", counted)
    params = {"text": "ignored", "file": encoded}
    r = client.post("/api/run", json={"name": "SHA-256", "params": params})
    assert r.json["output"] == hashlib.sha256(payload).hexdigest()
    assert calls == [1]
    assert client.get("/api/history").json[0]["bytes"] == len(payload)


def test_hash_inputs_and_limits(client):
    def run(params, name="SHA-256"):
        return client.post("/api/run", json={"name": name, "params": params, "save": False})

    text = "Lahore \u2600"
    result = run({"text": text}, "Compare hashes").json
    for label, algorithm in digests.items():
        h = hashlib.new(algorithm, text.encode())
        assert f"{label} · {h.hexdigest()}" in result["output"].splitlines()
        assert f"{label} → {h.digest_size * 8} bits" in result["steps"]
    assert run({}).json["output"] == hashlib.sha256(b"abc").hexdigest()
    assert run({"file": "!"}).status_code == 400
    oversized = base64.b64encode(bytes(262145)).decode()
    assert run({"file": oversized}).status_code == 400
    assert run({"text": "a" * 262145, "file": "YQ=="}, "PBKDF2").status_code == 400
    assert client.get("/api/history").json == []


def test_catalog_matches_registry(client):
    for _ in range(2):
        r = client.get("/api/catalog")
        assert r.json == list(catalog.values())
        assert r.cache_control.no_store


def test_history_keeps_newest_500_per_session(client):
    now = int(time.time())
    with client.session_transaction() as session:
        session["sid"] = "first"
    with closing(db()) as conn, conn:
        conn.executemany(
            "INSERT INTO events(owner,created,metrics) VALUES(?,?, '[]')",
            [(owner, now) for _ in range(500) for owner in ("first", "second")]
            + [("expired", now - 31 * 86400), ("second", now - 2 * 86400)],
        )
    assert client.post("/api/run", json={"name": "SHA-256"}).status_code == 200
    rows = client.get("/api/history").json
    assert len(rows) == 500 and rows[-1]["id"] == 3
    with closing(db()) as conn:
        totals = dict(conn.execute("SELECT owner,count(*) FROM events GROUP BY owner"))
        assert totals == {"first": 500, "second": 501}
    with client.session_transaction() as session:
        session["sid"] = "second"
    assert len(client.get("/api/history?days=1").json) == 500
    with closing(db()) as conn:
        assert conn.execute("SELECT count(*) FROM events").fetchone()[0] == 1000

