"""Brute-force solvers for ciphers with small keyspaces."""

import binascii
from typing import List, Tuple

from ciphers.caesar import CaesarCipher
from .frequency import english_score


def brute_force_caesar(ciphertext: str, top_n: int = 5) -> List[Tuple[int, str, float]]:
    """
    Try all 26 Caesar shifts. Returns the top N candidates sorted by
    English-likeness score (lower is better).

    Returns list of (shift, plaintext, score).
    """
    caesar = CaesarCipher()
    candidates = []
    for shift in range(26):
        plaintext = caesar.decrypt(ciphertext, shift)
        score = english_score(plaintext)
        candidates.append((shift, plaintext, score))

    candidates.sort(key=lambda x: x[2])
    return candidates[:top_n]


def brute_force_xor_single_byte(ciphertext_hex: str, top_n: int = 5) -> List[Tuple[int, str, float]]:
    """
    Brute-force a single-byte XOR key (256 possibilities).
    Input is hex-encoded ciphertext.

    Returns list of (key_byte, plaintext, score).
    """
    try:
        data = bytes.fromhex(ciphertext_hex.strip())
    except (ValueError, binascii.Error) as exc:
        raise ValueError("Ciphertext is not valid hex") from exc

    candidates = []
    for key_byte in range(256):
        decoded = bytes(b ^ key_byte for b in data)
        try:
            plaintext = decoded.decode("utf-8")
        except UnicodeDecodeError:
            plaintext = decoded.decode("latin-1")
        score = english_score(plaintext)
        candidates.append((key_byte, plaintext, score))

    candidates.sort(key=lambda x: x[2])
    return candidates[:top_n]
