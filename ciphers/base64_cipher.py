"""Base64 encoding/decoding. Not a cipher per se, but ubiquitous in CTF challenges."""

import base64
import binascii

from .base import Cipher


class Base64Cipher(Cipher):
    name = "base64"
    description = "Base64 encoding (not a cipher — provides no confidentiality). Common in CTF."
    requires_key = False

    def encrypt(self, plaintext: str, key=None) -> str:
        return base64.b64encode(plaintext.encode("utf-8")).decode("ascii")

    def decrypt(self, ciphertext: str, key=None) -> str:
        try:
            decoded = base64.b64decode(ciphertext.strip(), validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ValueError("Invalid Base64 input") from exc
        try:
            return decoded.decode("utf-8")
        except UnicodeDecodeError:
            return decoded.decode("latin-1")
