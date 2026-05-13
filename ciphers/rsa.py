"""
Educational RSA implementation.

WARNING: This is a textbook RSA implementation intended for learning
and demonstration purposes only. It does NOT use padding (OAEP / PKCS#1 v1.5)
and encrypts character-by-character, which makes it vulnerable to several
attacks (e.g. frequency analysis on the ciphertext). Do not use in production.
For real-world use, rely on a vetted library such as `cryptography` or `PyCryptodome`.
"""

import json
import secrets

from .base import Cipher


class RSACipher(Cipher):
    name = "rsa"
    description = "Textbook RSA (educational). Key is a JSON object with n, e (public) or n, d (private)."
    requires_key = True

    # ----- Number-theoretic primitives -----

    @staticmethod
    def is_prime(n: int, k: int = 40) -> bool:
        """Miller-Rabin primality test."""
        if n < 2:
            return False
        if n == 2 or n == 3:
            return True
        if n % 2 == 0:
            return False

        r, d = 0, n - 1
        while d % 2 == 0:
            r += 1
            d //= 2

        for _ in range(k):
            a = 2 + secrets.randbelow(n - 3)
            x = pow(a, d, n)
            if x == 1 or x == n - 1:
                continue
            for _ in range(r - 1):
                x = pow(x, 2, n)
                if x == n - 1:
                    break
            else:
                return False
        return True

    def generate_prime(self, bits: int) -> int:
        while True:
            num = secrets.randbits(bits)
            num |= (1 << (bits - 1)) | 1
            if self.is_prime(num):
                return num

    @staticmethod
    def gcd(a: int, b: int) -> int:
        while b:
            a, b = b, a % b
        return a

    @classmethod
    def extended_gcd(cls, a: int, b: int):
        if a == 0:
            return b, 0, 1
        gcd, x1, y1 = cls.extended_gcd(b % a, a)
        x = y1 - (b // a) * x1
        y = x1
        return gcd, x, y

    @classmethod
    def mod_inverse(cls, e: int, phi: int) -> int:
        gcd, x, _ = cls.extended_gcd(e, phi)
        if gcd != 1:
            raise ValueError("Modular inverse does not exist (e and phi(n) are not coprime)")
        return x % phi

    # ----- Key generation -----

    def generate_keys(self, key_size: int = 2048, exponent: int = 65537):
        """Returns (public_key_json, private_key_json)."""
        bits = key_size // 2

        p = self.generate_prime(bits)
        q = self.generate_prime(bits)
        while p == q:
            q = self.generate_prime(bits)

        n = p * q
        phi = (p - 1) * (q - 1)
        e = int(exponent)

        if e <= 1 or e >= phi:
            raise ValueError("Invalid e: it must be > 1 and < phi(n)")
        if e % 2 == 0:
            raise ValueError("Invalid e: must be odd")
        if self.gcd(e, phi) != 1:
            raise ValueError("e is not coprime with phi(n). Choose another value.")

        d = self.mod_inverse(e, phi)

        public_key = {"n": n, "e": e}
        private_key = {"n": n, "d": d, "p": p, "q": q}

        return json.dumps(public_key), json.dumps(private_key)

    # ----- Cipher interface -----

    def encrypt(self, plaintext: str, key: str = "") -> str:
        public_key = json.loads(key)
        n = public_key["n"]
        e = public_key["e"]
        encrypted_numbers = [pow(ord(c), e, n) for c in plaintext]
        return json.dumps(encrypted_numbers)

    def decrypt(self, ciphertext: str, key: str = "") -> str:
        private_key = json.loads(key)
        n = private_key["n"]
        d = private_key["d"]
        encrypted_numbers = json.loads(ciphertext)
        decrypted = [pow(num, d, n) for num in encrypted_numbers]
        return "".join(chr(num) for num in decrypted)

    # ----- Step-by-step visualization (kept for the Web UI) -----

    def encrypt_with_visualization(self, plaintext: str, public_key_str: str):
        steps = []
        public_key = json.loads(public_key_str)
        n = public_key["n"]
        e = public_key["e"]

        steps.append({
            "step": 1,
            "title": "Extract public key parameters",
            "description": "Read (n, e) from the public key.",
            "data": {
                "Modulus n": str(n)[:50] + "..." if len(str(n)) > 50 else str(n),
                "Exponent e": str(e),
                "Modulus size": f"{n.bit_length()} bits",
            },
        })

        numbers = [ord(c) for c in plaintext]
        steps.append({
            "step": 2,
            "title": "Convert text to numbers",
            "description": "Map each character to its Unicode code point.",
            "data": {
                "Plaintext": plaintext[:50] + "..." if len(plaintext) > 50 else plaintext,
                "Character count": len(numbers),
                "First values": str(numbers[:10]) + "..." if len(numbers) > 10 else str(numbers),
            },
        })

        steps.append({
            "step": 3,
            "title": "RSA encryption formula",
            "description": "Apply C = M^e mod n to every character code M.",
            "data": {
                "Formula": "C = M^e mod n",
                "e": str(e),
                "n": str(n)[:50] + "..." if len(str(n)) > 50 else str(n),
            },
        })

        encrypted_numbers = []
        examples_shown = 0
        for i, num in enumerate(numbers):
            encrypted_num = pow(num, e, n)
            encrypted_numbers.append(encrypted_num)
            if examples_shown < 3:
                steps.append({
                    "step": 4 + examples_shown,
                    "title": f'Encrypt character "{plaintext[i]}"',
                    "description": f"Compute {num}^{e} mod n",
                    "data": {
                        "Character": plaintext[i],
                        "Code (M)": num,
                        "Formula": f"{num}^{e} mod n",
                        "Result (C)": str(encrypted_num)[:50] + "..." if len(str(encrypted_num)) > 50 else str(encrypted_num),
                    },
                })
                examples_shown += 1

        if len(numbers) > 3:
            steps.append({
                "step": 7,
                "title": "Encrypt remaining characters",
                "description": f"Repeat the same process for the remaining {len(numbers) - 3} characters.",
                "data": {
                    "Total encrypted": f"{len(encrypted_numbers)} characters",
                    "Process": "Each character raised to power e modulo n",
                },
            })

        encrypted_str = json.dumps(encrypted_numbers)
        steps.append({
            "step": 8,
            "title": "Encode the result",
            "description": "Pack the array of encrypted numbers into a JSON string.",
            "data": {
                "Count": len(encrypted_numbers),
                "Output length": f"{len(encrypted_str)} characters",
                "Preview": encrypted_str[:150] + "..." if len(encrypted_str) > 150 else encrypted_str,
            },
        })

        return encrypted_str, steps
