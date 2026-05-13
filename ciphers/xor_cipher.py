"""XOR cipher with repeating key. Output is hex-encoded for portability."""

import binascii

from .base import Cipher


class XORCipher(Cipher):
    name = "xor"
    description = "XOR with a repeating key. Ciphertext is hex-encoded."
    requires_key = True

    @staticmethod
    def _xor_bytes(data: bytes, key: bytes) -> bytes:
        if not key:
            raise ValueError("XOR key must not be empty")
        return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))

    def encrypt(self, plaintext: str, key: str = "key") -> str:
        if not key:
            raise ValueError("XOR key must not be empty")
        result = self._xor_bytes(plaintext.encode("utf-8"), key.encode("utf-8"))
        return result.hex()

    def decrypt(self, ciphertext: str, key: str = "key") -> str:
        if not key:
            raise ValueError("XOR key must not be empty")
        try:
            data = bytes.fromhex(ciphertext.strip())
        except (ValueError, binascii.Error) as exc:
            raise ValueError("Ciphertext is not valid hex") from exc
        result = self._xor_bytes(data, key.encode("utf-8"))
        try:
            return result.decode("utf-8")
        except UnicodeDecodeError:
            # Fall back to latin-1 so we don't lose data on wrong-key inputs
            return result.decode("latin-1")
