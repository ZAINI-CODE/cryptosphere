# CryptoSphere development ledger

Base 5e0ddb4 • Flask, vanilla JS and Python 3.10 • clean main branch.
The desktop archive is a backup. Work targets the installed repository.

- [x] Inventory. The upstream CLI and web layer share ciphers. Four classical transforms, XOR, Base64, hashing, AES and RSA exist. One large tab view couples all web features. No history isolation, benchmark, course map, certificate lifecycle or chain model. Existing request logs include exception details. Avoid carrying those into the new API.
- [x] Add a typed-by-field catalog, bounded operations and tests. Preserve CLI and compatible routes. Leave upstream CTF helpers outside the web server.
- [x] Replace web shell and static assets with a responsive landing page, dashboard and reusable lab. Retain Flask and browser modules to avoid a second build and server.
- [x] Add private metadata history, reporting and performance measurements.
- [x] Verify navigation, calculations, failure handling, mobile layout, documentation and local startup.
- [x] Published the approved source repository. Hosting the application is a separate step.

## Release review

- [x] 65 tools, guided examples, a public home page and a responsive dashboard with per-browser settings.
- [x] First-block AES and DES round visualizations. Test vectors cover AES key sizes, intermediate states, the DES subkey and Feistel output, and inverse transforms. Runtime checks compare final primitive output with PyCryptodome.
- [x] Public certificate inventory, PEM import, direct and delegated issuance, certificate inspection and signed revocation lists. Validation is limited to one intermediate. Missing revocation data is reported as unresolved.
- [x] Fifteen guided lessons, four defensive decisions, course map, glossary and documentation.
- [x] Cookie-scoped history, measured benchmark series, CSV and browser print reports. The trend compares the latest 30 matching measurements.
- [x] Local Windows verification and Chrome. The selected suite ran 123 tests. The original standalone CTF tests are excluded.
- [x] GitHub Actions runs Linux verification and builds the non-root image. The smoke test waits for health and verifies a sample API response.
- [x] Public source at https://github.com/ZAINI-CODE/cryptosphere. Upstream history and license retained.

## Scope

Use fictional data. These exercises do not include cryptanalytic searches, key-reuse attacks or automated cipher solving. The consensus model uses weighted draws and cumulative work. The PKI exercise does not implement general browser certificate validation. Exercise timing includes trace generation while benchmarks time library operations separately.

A hosted service, independent security review, extensive load testing, full device and assistive-technology coverage and CI execution on every supported Python version are outside the verified release. Additional per-tool teaching diagrams and independent reference vectors remain opportunities for expansion.
