"""AES-256-GCM authenticated encryption.

Uses the `cryptography` library — never roll your own AES. This is a real,
production-grade cipher (unlike the educational RSA module).
"""

import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

from .base import Cipher


# PBKDF2 parameters: 200k iterations is a reasonable 2024+ default for HMAC-SHA256.
_PBKDF2_ITERATIONS = 200_000
_SALT_BYTES = 16
_NONCE_BYTES = 12  # GCM standard
_KEY_BYTES = 32    # AES-256


def _derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=_KEY_BYTES,
        salt=salt,
        iterations=_PBKDF2_ITERATIONS,
    )
    return kdf.derive(password.encode("utf-8"))


class AESCipher(Cipher):
    name = "aes"
    description = "AES-256-GCM. Key is a passphrase; salt + nonce are randomly generated per encryption."
    requires_key = True

    def encrypt(self, plaintext: str, key: str = "") -> str:
        if not key:
            raise ValueError("AES key (passphrase) must not be empty")

        salt = os.urandom(_SALT_BYTES)
        nonce = os.urandom(_NONCE_BYTES)
        aes_key = _derive_key(key, salt)
        aesgcm = AESGCM(aes_key)
        ct = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), associated_data=None)

        # Packed format: salt || nonce || ciphertext+tag, base64 for transport
        blob = salt + nonce + ct
        return base64.b64encode(blob).decode("ascii")

    def decrypt(self, ciphertext: str, key: str = "") -> str:
        if not key:
            raise ValueError("AES key (passphrase) must not be empty")

        try:
            blob = base64.b64decode(ciphertext.strip(), validate=True)
        except Exception as exc:
            raise ValueError("Ciphertext is not valid base64") from exc

        if len(blob) < _SALT_BYTES + _NONCE_BYTES + 16:  # 16 = GCM tag
            raise ValueError("Ciphertext is too short to be valid AES-GCM output")

        salt = blob[:_SALT_BYTES]
        nonce = blob[_SALT_BYTES:_SALT_BYTES + _NONCE_BYTES]
        ct = blob[_SALT_BYTES + _NONCE_BYTES:]

        aes_key = _derive_key(key, salt)
        aesgcm = AESGCM(aes_key)
        try:
            plaintext = aesgcm.decrypt(nonce, ct, associated_data=None)
        except Exception as exc:
            raise ValueError("Decryption failed — wrong key or corrupted ciphertext") from exc
        return plaintext.decode("utf-8")
