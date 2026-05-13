"""Tests for CTF helper tools."""

from ciphers.hashes import compute_hashes, identify_hash
from ctf_tools import (
    auto_solve,
    brute_force_caesar,
    brute_force_xor_single_byte,
    detect_cipher,
    english_score,
)


def test_md5_known_value():
    # "password" -> 5f4dcc3b5aa765d61d8327deb882cf99
    result = compute_hashes("password", ("md5",))
    assert result["md5"] == "5f4dcc3b5aa765d61d8327deb882cf99"


def test_sha256_known_value():
    # "abc" -> ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
    result = compute_hashes("abc", ("sha256",))
    assert result["sha256"] == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_identify_hash_md5_length():
    md5 = "5f4dcc3b5aa765d61d8327deb882cf99"
    candidates = identify_hash(md5)
    assert "MD5" in candidates


def test_identify_hash_sha256():
    sha256 = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    candidates = identify_hash(sha256)
    assert "SHA-256" in candidates


def test_english_score_real_english_lower_than_garbage():
    real = "the quick brown fox jumps over the lazy dog and the dog barks loudly"
    garbage = "zzzqxqxqxqxqxqxqxxxxqqqqxxxxqqqqzzzz"
    assert english_score(real) < english_score(garbage)


def test_brute_force_caesar_finds_correct_shift():
    # "Hello World" shifted by 7 -> "Olssv Dvysk"
    candidates = brute_force_caesar("Olssv Dvysk Olssv Dvysk Olssv Dvysk", top_n=5)
    # The best candidate should be a shift of 7
    shifts = [c[0] for c in candidates]
    assert 7 in shifts[:3]


def test_brute_force_xor_single_byte():
    # Encrypt with single-byte key 0x42
    plaintext = "this is a test message that should be long enough"
    encoded = "".join(f"{ord(c) ^ 0x42:02x}" for c in plaintext)
    candidates = brute_force_xor_single_byte(encoded, top_n=5)
    keys = [c[0] for c in candidates]
    assert 0x42 in keys[:3]


def test_detect_base64():
    encoded = "SGVsbG8sIFdvcmxkIQ=="
    guesses = detect_cipher(encoded)
    cipher_names = [g[0] for g in guesses]
    assert "base64" in cipher_names


def test_autosolve_rot13():
    # "Hello, World!" -> ROT13 -> "Uryyb, Jbeyq!"
    solutions = auto_solve("Uryyb, Jbeyq! This is a longer message for analysis.")
    plaintexts = [s["plaintext"] for s in solutions if s["plaintext"]]
    assert any("Hello" in pt or "hello" in pt for pt in plaintexts)


def test_autosolve_base64():
    encoded = "VGhpcyBpcyBhIHNlY3JldCBtZXNzYWdlLg=="
    solutions = auto_solve(encoded)
    plaintexts = [s["plaintext"] for s in solutions if s["plaintext"]]
    assert any("secret" in pt for pt in plaintexts)
