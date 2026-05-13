"""Frequency analysis utilities and English-likeness scoring."""

from collections import Counter
from typing import Dict


# Reference English letter frequencies (%). Source: standard tables (e.g. Wikipedia).
ENGLISH_FREQ = {
    "a":  8.167, "b":  1.492, "c":  2.782, "d":  4.253, "e": 12.702, "f":  2.228,
    "g":  2.015, "h":  6.094, "i":  6.966, "j":  0.153, "k":  0.772, "l":  4.025,
    "m":  2.406, "n":  6.749, "o":  7.507, "p":  1.929, "q":  0.095, "r":  5.987,
    "s":  6.327, "t":  9.056, "u":  2.758, "v":  0.978, "w":  2.360, "x":  0.150,
    "y":  1.974, "z":  0.074,
}


def letter_frequencies(text: str) -> Dict[str, float]:
    """Return letter frequency (%) of each a-z letter in `text`. Ignores non-letters."""
    letters = [c.lower() for c in text if c.isalpha()]
    if not letters:
        return {c: 0.0 for c in ENGLISH_FREQ}
    total = len(letters)
    counts = Counter(letters)
    return {c: counts.get(c, 0) / total * 100 for c in ENGLISH_FREQ}


def english_score(text: str) -> float:
    """
    Score how English-like a text is. Lower is better.

    Combines two signals:
    1. Chi-squared distance between observed letter frequencies and English reference.
    2. A penalty for non-printable / non-ASCII characters — without it, garbage
       bytes that contain a few English-looking letters can outrank real plaintext.
    """
    if not text:
        return float("inf")

    # Penalty: fraction of characters that are NOT printable ASCII or common whitespace.
    # Each "bad" char adds a large weight to the score.
    bad_chars = sum(
        1 for c in text
        if not (0x20 <= ord(c) < 0x7F or c in "\t\n\r")
    )
    bad_ratio = bad_chars / len(text)
    bad_penalty = bad_ratio * 1000  # heavy penalty for binary garbage

    letters = [c.lower() for c in text if c.isalpha()]
    if not letters:
        # No letters at all — guaranteed not English text
        return float("inf")

    total = len(letters)
    counts = Counter(letters)
    chi_squared = 0.0
    for letter, expected_pct in ENGLISH_FREQ.items():
        expected = expected_pct / 100 * total
        observed = counts.get(letter, 0)
        if expected > 0:
            chi_squared += (observed - expected) ** 2 / expected

    return chi_squared + bad_penalty
