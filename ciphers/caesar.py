"""Caesar cipher (shift cipher)."""

from .base import Cipher


class CaesarCipher(Cipher):
    name = "caesar"
    description = "Caesar (shift) cipher. Key is an integer shift (0-25)."
    requires_key = True

    @staticmethod
    def _shift(text: str, shift: int) -> str:
        result = []
        for ch in text:
            if "a" <= ch <= "z":
                result.append(chr((ord(ch) - ord("a") + shift) % 26 + ord("a")))
            elif "A" <= ch <= "Z":
                result.append(chr((ord(ch) - ord("A") + shift) % 26 + ord("A")))
            else:
                result.append(ch)
        return "".join(result)

    def encrypt(self, plaintext: str, key: int = 3) -> str:
        return self._shift(plaintext, int(key))

    def decrypt(self, ciphertext: str, key: int = 3) -> str:
        return self._shift(ciphertext, -int(key))
