"""Flask web UI for the crypto toolkit."""

import os
from datetime import datetime

from flask import Flask, render_template, request, jsonify

from ciphers import get_cipher, list_ciphers
from ciphers.hashes import compute_hashes, identify_hash, SUPPORTED_HASHES
from ciphers.rsa import RSACipher
from ctf_tools import (
    auto_solve,
    brute_force_caesar,
    brute_force_xor_single_byte,
    detect_cipher,
    letter_frequencies,
    ENGLISH_FREQ,
)


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(32)
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024  # 1 MB

os.makedirs("logs", exist_ok=True)
LOG_FILE = "logs/operations.log"


def log_operation(operation: str, details: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {operation}: {details}\n")


# ---------- Page ----------

@app.route("/")
def index():
    return render_template("index.html", ciphers=list_ciphers())


# ---------- Cipher endpoints ----------

@app.route("/api/encrypt", methods=["POST"])
def api_encrypt():
    try:
        data = request.get_json() or {}
        cipher_name = data.get("cipher", "").lower()
        text = data.get("text", "")
        key = data.get("key", "")

        cipher = get_cipher(cipher_name)
        if cipher.requires_key and not key:
            return jsonify({"success": False, "error": f"{cipher_name} requires a key"}), 400

        # Caesar wants an int
        if cipher_name == "caesar":
            try:
                key = int(key)
            except (TypeError, ValueError):
                return jsonify({"success": False, "error": "Caesar key must be an integer"}), 400

        result = cipher.encrypt(text, key) if cipher.requires_key else cipher.encrypt(text)
        log_operation("encrypt", f"{cipher_name}, {len(text)} chars")
        return jsonify({"success": True, "result": result})
    except Exception as exc:
        log_operation("encrypt error", str(exc))
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/api/decrypt", methods=["POST"])
def api_decrypt():
    try:
        data = request.get_json() or {}
        cipher_name = data.get("cipher", "").lower()
        text = data.get("text", "")
        key = data.get("key", "")

        cipher = get_cipher(cipher_name)
        if cipher.requires_key and not key:
            return jsonify({"success": False, "error": f"{cipher_name} requires a key"}), 400

        if cipher_name == "caesar":
            try:
                key = int(key)
            except (TypeError, ValueError):
                return jsonify({"success": False, "error": "Caesar key must be an integer"}), 400

        result = cipher.decrypt(text, key) if cipher.requires_key else cipher.decrypt(text)
        log_operation("decrypt", f"{cipher_name}, {len(text)} chars")
        return jsonify({"success": True, "result": result})
    except Exception as exc:
        log_operation("decrypt error", str(exc))
        return jsonify({"success": False, "error": str(exc)}), 400


# ---------- RSA-specific (key gen + visualization) ----------

@app.route("/api/rsa/generate", methods=["POST"])
def api_rsa_generate():
    try:
        data = request.get_json() or {}
        key_size = int(data.get("key_size", 2048))
        exponent = int(data.get("exponent", 65537))

        if key_size not in (1024, 2048, 4096):
            return jsonify({"success": False, "error": "Key size must be 1024, 2048, or 4096"}), 400

        rsa = RSACipher()
        public_key, private_key = rsa.generate_keys(key_size, exponent)
        log_operation("rsa key gen", f"{key_size}-bit, e={exponent}")
        return jsonify({"success": True, "public_key": public_key, "private_key": private_key})
    except Exception as exc:
        log_operation("rsa key gen error", str(exc))
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/api/rsa/encrypt-visualize", methods=["POST"])
def api_rsa_encrypt_visualize():
    try:
        data = request.get_json() or {}
        plaintext = data.get("plaintext", "")
        public_key = data.get("public_key", "")
        if not plaintext or not public_key:
            return jsonify({"success": False, "error": "Missing plaintext or public key"}), 400

        rsa = RSACipher()
        ciphertext, steps = rsa.encrypt_with_visualization(plaintext, public_key)
        log_operation("rsa visualize", f"{len(plaintext)} chars")
        return jsonify({"success": True, "ciphertext": ciphertext, "steps": steps})
    except Exception as exc:
        log_operation("rsa visualize error", str(exc))
        return jsonify({"success": False, "error": str(exc)}), 400


# ---------- Hashing ----------

@app.route("/api/hash", methods=["POST"])
def api_hash():
    try:
        data = request.get_json() or {}
        text = data.get("text", "")
        algorithms = data.get("algorithms") or list(SUPPORTED_HASHES)
        result = compute_hashes(text, tuple(algorithms))
        log_operation("hash", f"{len(algorithms)} algos, {len(text)} chars")
        return jsonify({"success": True, "result": result})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/api/identify-hash", methods=["POST"])
def api_identify_hash():
    try:
        data = request.get_json() or {}
        value = data.get("value", "")
        candidates = identify_hash(value)
        return jsonify({"success": True, "candidates": candidates})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


# ---------- CTF helpers ----------

@app.route("/api/frequency", methods=["POST"])
def api_frequency():
    try:
        data = request.get_json() or {}
        text = data.get("text", "")
        freqs = letter_frequencies(text)
        return jsonify({"success": True, "observed": freqs, "english": ENGLISH_FREQ})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/api/brute", methods=["POST"])
def api_brute():
    try:
        data = request.get_json() or {}
        cipher = data.get("cipher", "").lower()
        text = data.get("text", "")
        top = int(data.get("top", 5))

        if cipher == "caesar":
            results = brute_force_caesar(text, top_n=top)
            return jsonify({
                "success": True,
                "results": [{"key": s, "plaintext": pt, "score": sc} for s, pt, sc in results],
            })
        elif cipher == "xor":
            results = brute_force_xor_single_byte(text, top_n=top)
            return jsonify({
                "success": True,
                "results": [{"key": f"0x{kb:02x}", "plaintext": pt, "score": sc} for kb, pt, sc in results],
            })
        else:
            return jsonify({"success": False, "error": f"Brute-force not supported for {cipher!r}"}), 400
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/api/auto", methods=["POST"])
def api_auto():
    try:
        data = request.get_json() or {}
        text = data.get("text", "")
        top = int(data.get("top", 5))

        guesses = detect_cipher(text)
        solutions = auto_solve(text, max_results=top)
        # Score is a float that may be inf; sanitize for JSON
        for sol in solutions:
            if sol["score"] == float("inf"):
                sol["score"] = None
        log_operation("auto-solve", f"{len(text)} chars, {len(solutions)} candidates")
        return jsonify({
            "success": True,
            "guesses": [{"cipher": c, "confidence": conf, "reason": r} for c, conf, r in guesses],
            "solutions": solutions,
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


def run():
    """Entry point for the `crypto-toolkit-web` console script."""
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("FLASK_PORT", "5000"))
    app.run(debug=debug_mode, host=host, port=port)


if __name__ == "__main__":
    run()
