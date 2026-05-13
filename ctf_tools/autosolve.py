"""Auto-solver — combines the detector with brute-force solvers."""

from typing import List, Dict, Any

from ciphers import get_cipher
from .detector import detect_cipher
from .bruteforce import brute_force_caesar, brute_force_xor_single_byte
from .frequency import english_score


def auto_solve(ciphertext: str, max_results: int = 5) -> List[Dict[str, Any]]:
    """
    Run the detector, then try to decrypt with each candidate cipher.
    Returns a list of solution candidates with metadata, sorted by English-likeness.
    """
    guesses = detect_cipher(ciphertext)
    results: List[Dict[str, Any]] = []

    for cipher_name, confidence, reason in guesses:
        if cipher_name == "caesar":
            top = brute_force_caesar(ciphertext, top_n=3)
            for shift, plaintext, score in top:
                results.append({
                    "cipher": "caesar",
                    "key": shift,
                    "plaintext": plaintext,
                    "score": score,
                    "confidence": confidence,
                    "reason": reason,
                })

        elif cipher_name in ("rot13", "atbash"):
            try:
                cipher = get_cipher(cipher_name)
                plaintext = cipher.decrypt(ciphertext)
                results.append({
                    "cipher": cipher_name,
                    "key": None,
                    "plaintext": plaintext,
                    "score": english_score(plaintext),
                    "confidence": confidence,
                    "reason": reason,
                })
            except Exception as exc:
                results.append({
                    "cipher": cipher_name,
                    "key": None,
                    "plaintext": None,
                    "score": float("inf"),
                    "confidence": confidence,
                    "reason": f"{reason} — but decoding failed: {exc}",
                })

        elif cipher_name == "base64":
            try:
                cipher = get_cipher("base64")
                plaintext = cipher.decrypt(ciphertext)
                results.append({
                    "cipher": "base64",
                    "key": None,
                    "plaintext": plaintext,
                    "score": english_score(plaintext),
                    "confidence": confidence,
                    "reason": reason,
                })
            except Exception as exc:
                results.append({
                    "cipher": "base64",
                    "key": None,
                    "plaintext": None,
                    "score": float("inf"),
                    "confidence": confidence,
                    "reason": f"{reason} — but decoding failed: {exc}",
                })

        elif cipher_name == "xor":
            try:
                top = brute_force_xor_single_byte(ciphertext, top_n=3)
                for key_byte, plaintext, score in top:
                    results.append({
                        "cipher": "xor",
                        "key": f"0x{key_byte:02x}",
                        "plaintext": plaintext,
                        "score": score,
                        "confidence": confidence,
                        "reason": reason + " (single-byte key brute-force)",
                    })
            except Exception as exc:
                results.append({
                    "cipher": "xor",
                    "key": None,
                    "plaintext": None,
                    "score": float("inf"),
                    "confidence": confidence,
                    "reason": f"{reason} — but brute-force failed: {exc}",
                })

        # rsa/hash/binary/morse/vigenere: skip — they need extra info (key, wordlist, dict).

    results.sort(key=lambda r: (r["score"] if r["score"] is not None else float("inf")))
    return results[:max_results]
