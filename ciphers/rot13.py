"""ROT13 cipher (Caesar with fixed shift of 13)."""

from .base import Cipher
from .caesar import CaesarCipher


class ROT13Cipher(Cipher):
    name = "rot13"
    description = "ROT13 — Caesar cipher with a fixed shift of 13. Self-inverse."
    requires_key = False

    def __init__(self):
        self._caesar = CaesarCipher()

    def encrypt(self, plaintext: str, key=None) -> str:
        return self._caesar.encrypt(plaintext, 13)

    def decrypt(self, ciphertext: str, key=None) -> str:
        # ROT13 is self-inverse
        return self._caesar.encrypt(ciphertext, 13)
