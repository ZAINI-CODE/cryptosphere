# CryptoSphere

Interactive Cryptographic Algorithm Visualization and Performance Analysis Platform

Muhammad Zain · FA-23/BSCS/530 · BS Computer Science · Department of Computer Science · Lahore Garrison University · Information Security Lab CC6306

Explore a reversible cipher, check a signature, model a small chain and compare measurements. The 65 catalog entries include algorithms, utilities, experiments and a benchmark. Use only synthetic practice data.

![Running landing page](docs/screenshots/landing.png)
![Dashboard before any operations](docs/screenshots/overview.png)

## Run from the source directory

Python 3.10 or later. The installed Windows checkout already has its dependencies. Double-click `start.cmd` or run `.\.venv\Scripts\python.exe app.py`. For a new Windows environment use

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\start.cmd
```

On Linux use

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

Open [home](http://127.0.0.1:5000/) or the [dashboard](http://127.0.0.1:5000/dashboard). No frontend build or account is required. Press Ctrl+C in a foreground server terminal to stop. If port 5000 is busy, check the existing health endpoint before launching another server.

## Check a file locally

Run `python cli.py checksum "report.pdf"` to print SHA-256. To check a trusted digest, add `--expect` followed by its hexadecimal value. Select `--algorithm sha512` or `--algorithm sha3_256` when the reference uses that algorithm. The command reads one MiB at a time and sends no file data to the server. Exit codes are 0 for a printed digest or match, 1 for a mismatch and 2 for invalid input or a read error.

For a reproducible check, create a file containing exactly the three ASCII bytes abc without a newline. Its expected SHA-256 digest is ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad.

## First exercises

1. In AES-GCM, leave the key blank, execute and choose Use output. Execute again to recover your message. The Base64 envelope contains nonce, encrypted bytes and tag. Other block modes are unauthenticated. ECB exposes repeated blocks.
2. In ECDSA, generate keys, sign, then verify. Change a letter and verify again. An invalid signature is a successful execution of the verification operation.
3. In X.509, create a 365-day CA and a CSR with a different common name. Issue for 30 days. Validate, revoke and validate again. Retain the CRL when revoking further leaves. For a delegated issuer, create an intermediate with a distinct subject and shorter lifetime before the CSR. The tab inventory keeps 32 public records. Loading a public certificate clears its corresponding signing key. Supply matching PEM keys and the latest issuer CRLs separately. Trust is explicit and limited to one optional intermediate. There is no OS trust integration, hostname check or general path builder.
4. In Benchmark select a category and loop count. Compare like operations on the same generated payload. The timers exclude setup, except that encryption generates fresh nonces. Reports filter retained events and export CSV or browser print to PDF. The operation timer includes handler overhead. Browser and network latency are excluded.

## Read the first block

In AES-128, AES-192, AES-256, AES-GCM or DES, execute a sample and select a round in the result. Read AES bytes down columns. Shaded cells changed relative to the prior state. DES shows halves, expansion, round keys, substitution and permutations. The viewer checks the final primitive block against PyCryptodome. CBC applies an IV XOR outside the primitive, while CTR, CFB, OFB and GCM use forward encryption to generate the first mask in both directions. GCM tag generation is outside this viewer. Round keys appear on screen. Keep screenshots free of secrets.

The Learning center includes fifteen guided exercises and four interactive questions. Use the topic selector to find a lesson. Practice access decisions with fictional examples.

## Architecture and API

Waitress serves Flask, Jinja, CSS and native JavaScript modules from one origin. The existing framework allows the original Windows launch command. The registry in sphere/core.py supplies parameter schemas and implementations. arithmetic.py contains bounded classroom calculations, identity.py handles public keys and certificates, and labs.py holds the chain, comparison exercises and benchmarks. app.py validates requests, manages cookie scope and SQLite metadata, and applies headers and rate limits. The upstream CLI remains separate. Only a subset of old HTTP endpoints is compatible. The web app excludes upstream solving utilities.

- GET /health checks database access. GET /api/catalog returns name, group, description, level and fields. Lists specify valid options. Strings are defaults.
- POST /api/run with same-origin application/json, for example `{"name":"Caesar","params":{"text":"ABC","key":"3"},"save":false}`. All parameter values are strings. The response includes output DEF, ms, steps and fill for the next operation. File inputs are Base64. Accept up to 256 KiB of input and a 1 MiB request. Large encodings can exceed limits on reuse.
- GET /api/history returns current session events. DELETE /api/history with `{"id":1}` deletes a row or `{"all":true}` clears the session. A maximum of 500 events is kept per session. History activity prunes records over 30 days old. Shorter preferences apply on history reads.
- Error objects include error. Expect 400 for invalid data, 403 for unsuitable origin or media type, 413 for oversized requests and 429 for overload. The process limits POST and DELETE requests to 90 per minute per remote address.

## Verification

Activate the virtual environment and install requirements-dev.txt. Use an installed Google Chrome or run `python -m playwright install chrome`. Run `python -m pytest -q --ignore=tests/test_ctf_tools.py` for the web project, identity workflows, vectors and upstream cipher tests. The separate legacy CTF suite is outside this verification scope. The browser test uses an isolated SQLite file. Set CAPTURE=1 to regenerate the homepage and overview images. See [progress](docs/PROGRESS.md) for gaps.

## Publication and hosting

The public [CryptoSphere repository](https://github.com/ZAINI-CODE/cryptosphere) uses main. See [Actions](https://github.com/ZAINI-CODE/cryptosphere/actions) for build status. In the original Windows checkout the publication remote points here and origin belongs to upstream. Use git push publication HEAD:main from cryptosphere-release. Preserve the original MIT notice.

Use a single Python web service with persistent disk, install requirements.txt and start python app.py. Configure real environment variables from .env.example. The application does not read .env automatically. Set BIND_HOST=0.0.0.0, the platform PORT, an independent high-entropy SECRET_KEY, HTTPS_ONLY=1 behind a TLS terminator and DATABASE_PATH on private durable storage. Check /health, cookies and a complete round trip in staging. Apply proxy request limits and timeouts, review forwarded-client attribution, test load and restrict access before public use. SQLite and process-local throttling are designed for a single small instance. Static hosting alone cannot serve the API.

### Container deployment

Build with docker build -t cryptosphere . from the repository root. The image runs as UID 10001. Provide a writable persistent volume at /data, inject a random SECRET_KEY using the hosting service secret manager and forward HTTPS to port 5000 through a trusted proxy. A new named Docker volume inherits the image directory permissions. Check the mounted path when using a bind mount. Default HTTPS_ONLY=1 requires HTTPS for browser session cookies. Only disable it in isolated loopback testing. Verify GET /health, a test operation and session continuity after restart. Roll back to the prior image and a compatible database backup on failure.

## Credits

Based on [Crypto Toolkit](https://github.com/TasDos0101/crypto-toolkit), copyright (c) 2026 Zhandos Timuruly. MIT license retained. See THIRD_PARTY_NOTICES.md and SECURITY.md.

## Catalog and course scope

Weeks 1–2 are prerequisites and 8 and 16 assessments. The Course coverage page maps available exercises to weeks 3–7 and 9–15. The following catalog is generated from the installed handlers.

- **Asymmetric** — ElGamal, Textbook RSA, RSA-OAEP, Hybrid
- **Block ciphers** — DES, Triple DES, AES-128, AES-192, AES-256, AES-GCM
- **Blockchain** — Proof of work, Consensus
- **Certificates** — X.509
- **Classical** — Caesar, Substitution, Vigenère, Atbash, ROT13, Rail Fence, Columnar
- **Elliptic curves** — Finite field, ECDH
- **Experiments** — Digest comparison, Tag verification, Password verification
- **Hashing & HMAC** — MD5, SHA-1, SHA-224, SHA-256, SHA-384, SHA-512, SHA3-224, SHA3-256, SHA3-384, SHA3-512, HMAC-MD5, HMAC-SHA-256, HMAC-SHA-512, PBKDF2, Compare hashes
- **Key distribution** — Diffie-Hellman
- **Mathematics** — Add, Subtract, Multiply, Power, GCD, Extended Euclid, Modular inverse, Generate prime, Test prime, Fermat, Totient, CRT
- **Performance** — Benchmark
- **Signatures** — RSA-PSS, ECDSA, DSA, Lamport
- **Streams** — LCG, Secure random, XOR, Vernam, One-time pad, RC4, Salsa20
