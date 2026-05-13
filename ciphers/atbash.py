"""Atbash cipher (each letter mapped to its reverse: A<->Z, B<->Y, etc.)."""

from .base import Cipher


class AtbashCipher(Cipher):
    name = "atbash"
    description = "Atbash cipher. Each letter is replaced with its reverse-alphabet counterpart."
    requires_key = False

    @staticmethod
    def _atbash(text: str) -> str:
        result = []
        for ch in text:
            if "a" <= ch <= "z":
                result.append(chr(ord("z") - (ord(ch) - ord("a"))))
            elif "A" <= ch <= "Z":
                result.append(chr(ord("Z") - (ord(ch) - ord("A"))))
            else:
                result.append(ch)
        return "".join(result)

    def encrypt(self, plaintext: str, key=None) -> str:
        return self._atbash(plaintext)

    def decrypt(self, ciphertext: str, key=None) -> str:
        # Atbash is self-inverse
        return self._atbash(ciphertext)
