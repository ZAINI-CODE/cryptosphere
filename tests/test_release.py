import os, sys, subprocess, secrets
from app import app


def test_public_requires_secret(tmp_path):
    env = dict(
        os.environ,
        BIND_HOST="0.0.0.0",
        SECRET_KEY="",
        DATABASE_PATH=str(tmp_path / "db"),
    )
    process = subprocess.run(
        [sys.executable, "-c", "import app"], env=env, capture_output=True, timeout=30
    )
    assert process.returncode and b"Set SECRET_KEY" in process.stderr


def test_proxy_config(tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, "DATABASE", str(tmp_path / "events"))
    monkeypatch.setitem(app.config, "SESSION_COOKIE_SECURE", True)
    c = app.test_client()
    r = c.get("/", base_url="https://localhost")
    assert all(
        v in r.headers["Set-Cookie"] for v in ["Secure", "HttpOnly", "SameSite=Strict"]
    )
    assert "Strict-Transport-Security" in r.headers
    assert "unsafe-inline" not in r.headers["Content-Security-Policy"]
    assert (
        c.post(
            "/api/run", json={"name": "SHA-256", "params": {"text": "x" * 1048576}}
        ).status_code
        == 413
    )
