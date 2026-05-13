"""Abstract base class for all ciphers."""

from abc import ABC, abstractmethod
from typing import Any


class Cipher(ABC):
    """Common interface for symmetric and classical ciphers."""

    name: str = "cipher"
    description: str = ""
    requires_key: bool = True

    @abstractmethod
    def encrypt(self, plaintext: str, key: Any = None) -> str:
        """Encrypt plaintext, returning the ciphertext as a string."""

    @abstractmethod
    def decrypt(self, ciphertext: str, key: Any = None) -> str:
        """Decrypt ciphertext, returning the plaintext."""
