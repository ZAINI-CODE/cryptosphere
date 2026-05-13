"""Round-trip tests for every cipher in the registry."""

import json
import pytest

from ciphers import CIPHERS, get_cipher
from ciphers.rsa import RSACipher


CLASSICAL_KEYS = {
    "caesar": 7,
    "vigenere": "secret",
    "xor": "myxorkey",
    "aes": "correct horse battery staple",
}


@pytest.mark.parametrize("name", ["caesar", "rot13", "atbash", "vigenere", "xor", "base64", "aes"])
def test_roundtrip_classical_and_aes(name):
    cipher = get_cipher(name)
    plaintext = "Hello, World! 123 — symbols & punctuation."
    if cipher.requires_key:
        key = CLASSICAL_KEYS[name]
        ct = cipher.encrypt(plaintext, key)
        pt = cipher.decrypt(ct, key)
    else:
        ct = cipher.encrypt(plaintext)
        pt = cipher.decrypt(ct)
    assert pt == plaintext


def test_rot13_self_inverse():
    cipher = get_cipher("rot13")
    text = "The quick brown fox"
    assert cipher.encrypt(cipher.encrypt(text)) == text


def test_atbash_self_inverse():
    cipher = get_cipher("atbash")
    text = "Hello World"
    assert cipher.encrypt(cipher.encrypt(text)) == text


def test_caesar_known_value():
    cipher = get_cipher("caesar")
    assert cipher.encrypt("abc", 3) == "def"
    assert cipher.decrypt("def", 3) == "abc"


def test_vigenere_known_value():
    cipher = get_cipher("vigenere")
    # Classic example: plaintext "ATTACKATDAWN", key "LEMON" -> "LXFOPVEFRNHR"
    assert cipher.encrypt("ATTACKATDAWN", "LEMON") == "LXFOPVEFRNHR"


def test_xor_empty_key_rejected():
    cipher = get_cipher("xor")
    with pytest.raises(ValueError):
        cipher.encrypt("hello", "")


def test_aes_wrong_key_fails():
    cipher = get_cipher("aes")
    ct = cipher.encrypt("secret message", "right key")
    with pytest.raises(ValueError):
        cipher.decrypt(ct, "wrong key")


def test_aes_uniqueness():
    """Same plaintext, same key -> different ciphertext each time (random nonce/salt)."""
    cipher = get_cipher("aes")
    ct1 = cipher.encrypt("hi", "key")
    ct2 = cipher.encrypt("hi", "key")
    assert ct1 != ct2


def test_rsa_roundtrip_small_key():
    rsa = RSACipher()
    pub, priv = rsa.generate_keys(1024, 65537)
    plaintext = "Hello, мир!"
    ct = rsa.encrypt(plaintext, pub)
    pt = rsa.decrypt(ct, priv)
    assert pt == plaintext


def test_rsa_rejects_even_exponent():
    rsa = RSACipher()
    with pytest.raises(ValueError):
        rsa.generate_keys(1024, 4)


def test_registry_includes_all_ciphers():
    expected = {"caesar", "rot13", "atbash", "vigenere", "xor", "base64", "aes", "rsa"}
    assert expected.issubset(set(CIPHERS.keys()))
