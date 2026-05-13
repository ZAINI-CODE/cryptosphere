"""Heuristic cipher detector.

Given a piece of suspicious text, suggest what encoding/cipher it might be.
This is intentionally a *suggestion* engine — CTF challenges often need
human verification of the guesses.
"""

import re
import string
from typing import Dict, List, Tuple


# A "guess" is (cipher_name, confidence_0_to_1, reason).
Guess = Tuple[str, float, str]


def _is_hex(s: str) -> bool:
    s = s.strip().lower().replace(" ", "")
    return bool(s) and len(s) % 2 == 0 and all(c in "0123456789abcdef" for c in s)


def _is_base64(s: str) -> bool:
    s = s.strip()
    if not s or len(s) % 4 != 0:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9+/]+={0,2}", s))


def _is_binary(s: str) -> bool:
    s = s.strip().replace(" ", "")
    return bool(s) and all(c in "01" for c in s) and len(s) >= 8


def _looks_like_morse(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    allowed = set(".-/ \t\n")
    return all(c in allowed for c in s) and ("." in s or "-" in s)


def _looks_like_rsa_blob(s: str) -> bool:
    """Our textbook RSA outputs a JSON array of large integers."""
    s = s.strip()
    if not (s.startswith("[") and s.endswith("]")):
        return False
    # Quick check: comma-separated integers, at least one of them very large
    try:
        import json
        arr = json.loads(s)
        return isinstance(arr, list) and len(arr) > 0 and all(isinstance(x, int) for x in arr) \
            and max(arr) > 10**10
    except Exception:
        return False


def _alpha_ratio(s: str) -> float:
    if not s:
        return 0.0
    letters = sum(1 for c in s if c.isalpha())
    return letters / len(s)


def detect_cipher(text: str) -> List[Guess]:
    """
    Return a list of plausible ciphers/encodings sorted by confidence (desc).
    """
    text = text.strip()
    guesses: List[Guess] = []

    if not text:
        return guesses

    if _looks_like_rsa_blob(text):
        guesses.append(("rsa", 0.9, "Input is a JSON array of large integers — matches textbook RSA output"))

    if _is_binary(text):
        guesses.append(("binary", 0.85, "Input contains only 0s and 1s"))

    if _looks_like_morse(text):
        guesses.append(("morse", 0.85, "Input contains only '.', '-', '/', and spaces"))

    if _is_hex(text):
        # Hex could be XOR ciphertext, a hash, or just binary data
        length = len(text.replace(" ", ""))
        if length in (32, 40, 56, 64, 96, 128):
            guesses.append(("hash", 0.7, f"Hex string of length {length} — matches a common hash output"))
        guesses.append(("xor", 0.4, "Input is valid hex — could be XOR ciphertext"))

    if _is_base64(text) and len(text) >= 8:
        guesses.append(("base64", 0.75, "Input matches Base64 alphabet and padding rules"))

    # Letter-based ciphers — only if the text is mostly alphabetic
    if _alpha_ratio(text) > 0.6:
        guesses.append(("caesar", 0.5, "Text is alphabetic — could be a Caesar/ROT/Atbash variant"))
        guesses.append(("rot13", 0.3, "Text is alphabetic — try ROT13"))
        guesses.append(("atbash", 0.3, "Text is alphabetic — try Atbash"))
        guesses.append(("vigenere", 0.3, "Text is alphabetic — could also be Vigenère"))

    guesses.sort(key=lambda g: g[1], reverse=True)
    return guesses
