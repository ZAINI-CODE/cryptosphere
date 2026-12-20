"""Single-origin CryptoSphere application."""

import os, secrets, time, json, sqlite3, threading
from collections import deque
from contextlib import closing
from pathlib import Path
from flask import Flask, request, render_template, jsonify, session
from werkzeug.exceptions import HTTPException
from sphere import arithmetic, identity, labs
from sphere.core import catalog, invoke, InputError, raw
from ciphers import get_cipher
from ciphers.hashes import compute_hashes, identify_hash, SUPPORTED_HASHES

app = Flask(__name__)
app.json.sort_keys = False


def session_secret():
    if os.getenv("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    if (
        os.getenv("HTTPS_ONLY") == "1"
        or os.getenv("BIND_HOST", "127.0.0.1") != "127.0.0.1"
    ):
        raise RuntimeError("Set SECRET_KEY for public or HTTPS deployments")
    path = Path(app.instance_path) / "session.key"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        with os.fdopen(
            os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb"
        ) as f:
            f.write(secrets.token_bytes(32))
    key = path.read_bytes()
    if len(key) != 32:
        raise RuntimeError("Invalid local session key")
    return key


app.config.update(
    SECRET_KEY=session_secret(),
    MAX_CONTENT_LENGTH=1024 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Strict",
    SESSION_COOKIE_SECURE=os.getenv("HTTPS_ONLY") == "1",
    DATABASE=os.getenv(
        "DATABASE_PATH", str(Path(app.instance_path) / "history.sqlite3")
    ),
)
lock = threading.Lock()
requests_by_ip = {}
slots = threading.BoundedSemaphore(3)
# All tools register during import. Reuse only the public schema, never run data.
catalog_json = app.json.response(list(catalog.values())).get_data()


def db():
    path = Path(app.config["DATABASE"])
    path.parent.mkdir(exist_ok=True, parents=True)
    conn = sqlite3.connect(path, timeout=4)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS events(
        id INTEGER PRIMARY KEY, owner TEXT, created INTEGER, name TEXT,
        operation TEXT, ms REAL, status TEXT, bytes INTEGER, metrics TEXT)""")
    conn.execute("CREATE INDEX IF NOT EXISTS owner_date ON events(owner,created)")
    conn.execute("CREATE INDEX IF NOT EXISTS events_created ON events(created)")
    conn.execute("CREATE INDEX IF NOT EXISTS events_owner_id ON events(owner,id)")
    return conn


def owner():
    if "sid" not in session:
        session["sid"] = secrets.token_urlsafe(24)
        session.permanent = True
    return session["sid"]


def error(message, status=400):
    return jsonify(error=message, success=False), status


@app.before_request
def guard():
    if request.method not in ("HEAD", "GET", "OPTIONS"):
        if not request.is_json or request.headers.get("Sec-Fetch-Site") == "cross-site":
            return error("Same-origin JSON required.", 403)
        ip = request.remote_addr
        now = time.monotonic()
        with lock:
            if len(requests_by_ip) > 4096:
                for key in list(requests_by_ip):
                    if requests_by_ip[key][-1] < now - 60:
                        del requests_by_ip[key]
                if len(requests_by_ip) > 4096:
                    return error("Server busy.", 429)
            q = requests_by_ip.setdefault(ip, deque())
            while q and q[0] < now - 60:
                q.popleft()
            if len(q) >= 90:
                return error("Too many operations. Wait one minute.", 429)
            q.append(now)
        if type(request.get_json()) != dict:
            return error("Expected a JSON object.")


@app.after_request
def headers(response):
    response.headers.update(
        {
            "Cache-Control": "no-store",
            "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'self'; form-action 'self'",
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
            "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
        }
    )
    if app.config["SESSION_COOKIE_SECURE"]:
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response


@app.errorhandler(Exception)
def failed(exc):
    if isinstance(exc, HTTPException):
        return error(exc.name, exc.code)
    app.logger.error("Request failed (%s)", type(exc).__name__)
    return error("Request could not be completed.", 500)


@app.get("/")
@app.get("/dashboard")
def page():
    owner()
    return render_template("index.html", dashboard=request.path == "/dashboard")


@app.get("/health")
def health():
    with closing(db()) as conn:
        conn.execute("SELECT 1")
    return jsonify(status="ok")


@app.get("/api/catalog")
def listing():
    return app.response_class(catalog_json, mimetype="application/json")


def retain(conn, days):
    conn.execute("DELETE FROM events WHERE created<?", (int(time.time()) - 30 * 86400,))
    if days < 30:
        conn.execute(
            "DELETE FROM events WHERE owner=? AND created<?",
            (owner(), int(time.time()) - days * 86400),
        )


@app.route("/api/history", methods=["GET", "DELETE"])
def history():
    days = (
        int(request.args.get("days", "30"))
        if request.args.get("days", "30") in ("1", "7", "30")
        else 30
    )
    with closing(db()) as conn, conn:
        if request.method == "DELETE":
            data = request.get_json()
            if data.get("all") is True:
                conn.execute("DELETE FROM events WHERE owner=?", (owner(),))
            elif type(data.get("id")) == int:
                conn.execute(
                    "DELETE FROM events WHERE owner=? AND id=?", (owner(), data["id"])
                )
            else:
                return error("Specify an event id or all.")
        retain(conn, days)
        return jsonify(
            [
                dict(dict(r), metrics=json.loads(r["metrics"]))
                for r in conn.execute(
                    "SELECT id,created,name,operation,ms,status,bytes,metrics FROM events WHERE owner=? ORDER BY id DESC LIMIT 500",
                    (owner(),),
                )
            ]
        )


@app.post("/api/run")
def execute():
    data = request.get_json()
    name = data.get("name")
    p = data.get("params", {})
    if (
        type(name) != str
        or name not in catalog
        or type(p) != dict
        or any(type(v) != str for v in p.values())
    ):
        return error("Check the operation and parameters.")
    if not slots.acquire(False):
        return error("All workers are busy. Retry shortly.", 429)
    start = time.perf_counter_ns()
    value = {}
    failure = None
    size = 0
    try:
        fields = catalog[name]["fields"]
        payload = (
            raw(p["file"])
            if "file" in fields and p.get("file")
            else p.get("text", fields.get("text", "")).encode()
        )
        size = len(payload)
        if size > 262144:
            raise InputError("Maximum input is 256 KiB.")
        value = invoke(name, p, payload=payload)
        if name == "Benchmark":
            size = value["rows"][0]["bytes"]
    except InputError as ex:
        failure = str(ex)
    except Exception:
        failure = "Check the format, key, signature and parameters. Verification or decoding failed."
    finally:
        slots.release()
    ms = round((time.perf_counter_ns() - start) / 1e6, 6)
    op = "Run"
    for k in ("action", "category"):
        choices = catalog[name]["fields"].get(k)
        if isinstance(choices, list) and p.get(k, choices[0]) in choices:
            op = p.get(k, choices[0])
    if data.get("save") is not False:
        with closing(db()) as conn, conn:
            retain(conn, 30)
            conn.execute(
                "INSERT INTO events(owner,created,name,operation,ms,status,bytes,metrics) VALUES (?,?,?,?,?,?,?,?)",
                (
                    owner(),
                    int(time.time()),
                    name,
                    op,
                    ms,
                    "Failed" if failure else "Success",
                    size,
                    json.dumps(value.get("rows", [])),
                ),
            )
            conn.execute(
                """DELETE FROM events WHERE owner=? AND id <= (
                    SELECT id FROM events WHERE owner=? ORDER BY id DESC LIMIT 1 OFFSET 500
                )""",
                (owner(), owner()),
            )
    if failure:
        return jsonify(error=failure, ms=ms), 400
    return jsonify(**value, ms=ms)


@app.post("/api/encrypt")
@app.post("/api/decrypt")
@app.post("/api/hash")
@app.post("/api/identify-hash")
@app.post("/api/rsa/generate")
def compatibility():
    d = request.get_json()
    text = d.get("text", "")
    try:
        if request.path.endswith("/hash"):
            names = d.get("algorithms") or list(SUPPORTED_HASHES)
            if len(names) > 16:
                return error("Too many digests.")
            out = compute_hashes(text, tuple(names))
        elif request.path.endswith("identify-hash"):
            return jsonify(success=True, candidates=identify_hash(d["value"]))
        elif request.path.endswith("generate"):
            if (
                int(d.get("key_size", 2048)) != 2048
                or int(d.get("exponent", 65537)) != 65537
            ):
                return error("Use RSA-2048 and 65537.")
            key = identity.generate("RSA")
            return jsonify(
                success=True,
                public_key=identity.public(key.public_key()),
                private_key=identity.private(key),
            )
        else:
            n = d["cipher"].lower()
            if n not in ("caesar", "atbash", "rot13", "vigenere", "base64", "xor"):
                return error("Use the CryptoSphere catalog for this operation.")
            c = get_cipher(n)
            fn = c.encrypt if request.path.endswith("encrypt") else c.decrypt
            key = d.get("key", "")
            out = (
                fn(text, int(key) if n == "caesar" else key)
                if c.requires_key
                else fn(text)
            )
        return jsonify(success=True, result=out)
    except Exception:
        return error("Invalid parameters.")


def run():
    from waitress import serve

    serve(
        app,
        host=os.getenv("BIND_HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
        max_request_body_size=1048576,
        threads=4,
    )


if __name__ == "__main__":
    run()
