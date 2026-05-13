"""Vigenère cipher."""

from .base import Cipher


class VigenereCipher(Cipher):
    name = "vigenere"
    description = "Vigenère cipher. Key is a word; each letter shifts plaintext by its position in the alphabet."
    requires_key = True

    @staticmethod
    def _process(text: str, key: str, decrypt: bool = False) -> str:
        if not key or not key.isalpha():
            raise ValueError("Vigenère key must be a non-empty alphabetic string")

        key = key.lower()
        result = []
        key_index = 0

        for ch in text:
            if "a" <= ch <= "z":
                shift = ord(key[key_index % len(key)]) - ord("a")
                if decrypt:
                    shift = -shift
                result.append(chr((ord(ch) - ord("a") + shift) % 26 + ord("a")))
                key_index += 1
            elif "A" <= ch <= "Z":
                shift = ord(key[key_index % len(key)]) - ord("a")
                if decrypt:
                    shift = -shift
                result.append(chr((ord(ch) - ord("A") + shift) % 26 + ord("A")))
                key_index += 1
            else:
                result.append(ch)

        return "".join(result)

    def encrypt(self, plaintext: str, key: str = "key") -> str:
        return self._process(plaintext, key, decrypt=False)

    def decrypt(self, ciphertext: str, key: str = "key") -> str:
        return self._process(ciphertext, key, decrypt=True)
