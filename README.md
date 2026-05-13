# 🔐 Crypto Toolkit

A multi-cipher cryptography toolkit for learning, experimentation, and CTF challenges. Includes classical ciphers, modern symmetric encryption (AES-256-GCM), an educational textbook RSA implementation with step-by-step visualization, hashing tools, and CTF helpers (cipher auto-detection, brute-force, frequency analysis).

Comes with **both** a polished web UI (Flask) and a feature-rich CLI (with `rich`-powered output).

---

## ✨ Features

### 🔡 Classical ciphers
- **Caesar** (configurable shift)
- **ROT13**
- **Atbash**
- **Vigenère**
- **XOR** (repeating key, hex-encoded output)
- **Base64** encoding

### 🔒 Modern symmetric
- **AES-256-GCM** — authenticated encryption with PBKDF2 (200k iterations) key derivation, random salt and nonce per message. Uses the vetted `cryptography` library.

### 🔑 Public-key (educational)
- **RSA** — textbook implementation built from scratch:
  - Miller–Rabin primality test (40 rounds)
  - Cryptographically secure random number generation via the `secrets` module
  - Extended Euclidean algorithm for the modular inverse
  - Configurable key size (1024 / 2048 / 4096 bits) and public exponent
  - **Step-by-step visualization** of the encryption process in the web UI

### 🧮 Hashing
- MD5, SHA-1, SHA-224, SHA-256, SHA-384, SHA-512
- **Hash type identifier** — guess the algorithm from a digest's format

### 🚩 CTF helpers
- **Cipher auto-detector** — given mystery text, guess what encoding/cipher it is
- **Auto-solver** — try multiple ciphers and rank candidate plaintexts by English-likeness (chi-squared scoring)
- **Brute-force**: Caesar (26 keys) and single-byte XOR (256 keys)
- **Frequency analysis** with English reference frequencies

---

## 🚀 Quick start

Requires Python 3.10+.

```bash
git clone https://github.com/<your-username>/crypto-toolkit.git
cd crypto-toolkit

python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows
.venv\Scripts\activate

pip install -r requirements.txt
```

### Run the web UI

```bash
python app.py
```

Open <http://127.0.0.1:5000>.

### Run the CLI

```bash
# List ciphers
python cli.py list
```

### Install as a global CLI tool

You can install the toolkit as a regular Python package so the commands work from anywhere in your terminal — just like `git`, `nmap`, or any other system tool:

```bash
pip install .
```

After that, two commands become available globally (inside your active environment):

```bash
crypto-toolkit list
crypto-toolkit auto "Uryyb, Jbeyq!"
crypto-toolkit-web                       # launches the Flask web UI
```

For development, install in editable mode so your code changes take effect immediately without reinstalling:

```bash
pip install -e .
```

### CLI usage examples

```bash

# Encrypt / decrypt
python cli.py encrypt caesar "hello world" --key 3
python cli.py decrypt vigenere "Lxfopv Ef Rnhr" --key LEMON
python cli.py encrypt aes "secret message" --key "my passphrase"

# Hashing
python cli.py hash "password"
python cli.py identify-hash "5f4dcc3b5aa765d61d8327deb882cf99"

# CTF helpers
python cli.py freq "Some piece of suspicious text..."
python cli.py brute caesar "Khoor zruog"
python cli.py brute xor "1c0111001f010100061a024b53535009181c"
python cli.py auto "Uryyb, Jbeyq!"

# RSA
python cli.py rsa-gen --bits 2048
```

Run `python cli.py --help` (or `python cli.py <command> --help`) for full usage.

> 💡 If you installed with `pip install .`, replace `python cli.py` with `crypto-toolkit` in all examples above.

---

## 🧪 Tests

```bash
pip install -r requirements-dev.txt
pytest -v
```

Includes round-trip tests for every cipher, known-value tests (e.g. the classic "ATTACKATDAWN" / "LEMON" Vigenère vector), AES wrong-key rejection, RSA generation, and CTF tool correctness (frequency scoring, brute-force resolution, auto-solve).

---

## 📁 Project structure

```
crypto-toolkit/
├── app.py                    # Flask web application
├── cli.py                    # Command-line interface
├── ciphers/
│   ├── base.py               # Abstract Cipher base class
│   ├── caesar.py
│   ├── rot13.py
│   ├── atbash.py
│   ├── vigenere.py
│   ├── xor_cipher.py
│   ├── base64_cipher.py
│   ├── aes.py                # AES-256-GCM via `cryptography`
│   ├── rsa.py                # Educational textbook RSA
│   └── hashes.py             # Hash computation and identification
├── ctf_tools/
│   ├── frequency.py          # English-likeness scoring (chi-squared)
│   ├── bruteforce.py         # Caesar / XOR brute-force
│   ├── detector.py           # Heuristic cipher identifier
│   └── autosolve.py          # Combined detect + solve pipeline
├── tests/                    # pytest test suite
├── templates/index.html
├── static/css/style.css
├── static/js/script.js
├── requirements.txt
├── requirements-dev.txt
├── .env.example
└── README.md
```

---

## ⚙️ Configuration

Copy `.env.example` to `.env` and customize:

```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"  # generate a SECRET_KEY
```

| Variable      | Default     | Notes                                                                                                  |
|---------------|-------------|--------------------------------------------------------------------------------------------------------|
| `SECRET_KEY`  | random      | Used by Flask for sessions.                                                                            |
| `FLASK_DEBUG` | `0`         | Set to `1` only for local dev. Debug mode exposes a remote Python console — **never** enable publicly. |
| `FLASK_HOST`  | `127.0.0.1` | Local-only binding is the default.                                                                     |
| `FLASK_PORT`  | `5000`      |                                                                                                        |

---

## 🛠 Tech stack

- **Backend:** Python 3.10+, Flask
- **Cryptography:** `cryptography` library (AES); custom implementation of Miller–Rabin, extended Euclidean algorithm, and modular exponentiation for RSA
- **CLI:** `argparse` + `rich` for tables, panels, and color output
- **Frontend:** vanilla HTML / CSS / JavaScript (no frameworks)
- **Tests:** `pytest`

---

## ⚠️ Security notes

This project mixes **production-grade** and **educational** components on purpose:

- ✅ **AES** uses a vetted library with proper authenticated encryption (GCM), random nonces, and PBKDF2 key derivation. Safe for general use.
- ❌ **RSA** is a textbook implementation. It encrypts character-by-character with no padding (OAEP / PKCS#1 v1.5), which makes it vulnerable to chosen-plaintext attacks, frequency analysis on the ciphertext, and other well-known weaknesses. **Do not protect real data with it.** It exists to demonstrate the math and let you visualize the algorithm.
- The web UI has no authentication, rate limiting, or HTTPS. Intended for local use and demos.

For real-world cryptography, use the [`cryptography`](https://cryptography.io/) library directly.

---

## 📸 Screenshots

### 🌐 Web Interface
| Main Dashboard | RSA Visualization |
| :--- | :--- |
| ![Main Dashboard](docs/screenshots/WEB_main.png) | ![RSA Visualization](docs/screenshots/encrypt_with_visual.png) |

### 💻 CLI Terminal
| Cipher List | Auto-detector |
| :--- | :--- |
| ![CLI List](docs/screenshots/cli_list.png) | ![Auto-detector](docs/screenshots/cli_auto.png) |

---

## 📄 License

MIT — see [LICENSE](LICENSE).
