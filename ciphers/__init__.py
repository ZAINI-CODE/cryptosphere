"""Cipher registry — central place to look up cipher instances by name."""

from .aes import AESCipher
from .atbash import AtbashCipher
from .base import Cipher
from .base64_cipher import Base64Cipher
from .caesar import CaesarCipher
from .rot13 import ROT13Cipher
from .rsa import RSACipher
from .vigenere import VigenereCipher
from .xor_cipher import XORCipher


CIPHERS = {
    cipher.name: cipher
    for cipher in (
        CaesarCipher(),
        ROT13Cipher(),
        AtbashCipher(),
        VigenereCipher(),
        XORCipher(),
        Base64Cipher(),
        AESCipher(),
        RSACipher(),
    )
}


def get_cipher(name: str) -> Cipher:
    """Look up a cipher by name (case-insensitive)."""
    cipher = CIPHERS.get(name.lower())
    if cipher is None:
        raise ValueError(
            f"Unknown cipher: {name!r}. Available: {', '.join(sorted(CIPHERS))}"
        )
    return cipher


def list_ciphers():
    """Return list of (name, description, requires_key) tuples."""
    return [(c.name, c.description, c.requires_key) for c in CIPHERS.values()]


__all__ = ["Cipher", "CIPHERS", "get_cipher", "list_ciphers"]
