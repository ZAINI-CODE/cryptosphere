"""Catalog doubles as a form schema and request allowlist."""

import base64, hashlib, hmac, secrets, string
from Crypto.Cipher import AES, DES, DES3, ARC4, Salsa20
from Crypto.Util.Padding import pad, unpad

catalog = {}
handlers = {}
ED = "Teaching only"
LEG = "Legacy · insecure"
MOD = "Library"
TEXT = "Meet me at noon"
modes = ["CBC", "CTR", "CFB", "OFB", "ECB"]


def register(group, name, description, fields, handler, level=ED):
    catalog[name] = dict(
        group=group, name=name, description=description, fields=fields, level=level
    )
    handlers[name] = handler


class InputError(ValueError):
    pass


def check(ok, msg="Check your input and parameters."):
    if not ok:
        raise InputError(msg)


def integer(v, lo=0, hi=1000000):
    check(len(str(v)) < 20 and str(v).lstrip("-").isdigit(), "Enter a whole number.")
    n = int(v)
    check(lo <= n <= hi, f"Choose a value from {lo} to {hi}.")
    return n


def b64(b):
    return base64.b64encode(b).decode()


def raw(s):
    return base64.b64decode(s, validate=True)


def result(out, *steps, **fill):
    return dict(output=str(out), steps=list(map(str, steps)), fill=fill)


def invoke(name, params, *, payload=None):
    check(type(params) == dict and name in catalog, "Unknown operation.")
    data = {}
    for k, v in catalog[name]["fields"].items():
        val = params.get(k, v[0] if isinstance(v, list) else v)
        check(
            type(val) == str and (not isinstance(v, list) or val in v), f"Invalid {k}."
        )
        data[k] = val
    handler = handlers[name]
    if handler is digest:
        return handler(name, **data, payload=payload)
    return handler(name, **data)


pair = ["Encrypt", "Decrypt"]
alpha = string.ascii_uppercase


def classical(name, action, text, key=""):
    check(0 < len(text) <= 32000, "Enter up to 32,000 characters.")
    reverse = action == "Decrypt"
    if name in ("Rail Fence", "Columnar"):
        if name == "Rail Fence":
            n = integer(key, 2, 64)
            order = sorted(
                range(len(text)), key=lambda i: abs((i + n - 1) % (2 * n - 2) - n + 1)
            )
        else:
            check(2 <= len(key) <= 64, "Use 2–64 column labels.")
            order = sorted(
                range(len(text)), key=lambda i: (key[i % len(key)], i % len(key))
            )
        if reverse:
            order = sorted(range(len(text)), key=order.__getitem__)
        return result(
            "".join(text[i] for i in order),
            *[
                f"Output {j+1} ← input {i+1} · {text[i]}"
                for j, i in enumerate(order[:64])
            ],
        )
    if name == "Substitution":
        check(
            sorted(key.upper()) == list(alpha) and key.isascii(),
            "Enter each letter A–Z exactly once.",
        )
        mapping = key.upper()
    elif name == "Atbash":
        mapping = alpha[::-1]
    else:
        if name == "Vigenère":
            check(
                0 < len(key) <= 128 and key.isascii() and key.isalpha(),
                "Enter 1–128 letters A–Z.",
            )
            shifts = [alpha.index(c) for c in key.upper()]
        else:
            shifts = [13 if name == "ROT13" else integer(key, -9999, 9999) % 26]
        mapping = None
    out = []
    steps = []
    j = 0
    for c in text:
        if not (c.isascii() and c.isalpha()):
            out.append(c)
            continue
        x = alpha.index(c.upper())
        if mapping:
            y = mapping.index(c.upper()) if reverse else alpha.index(mapping[x])
            expr = f"{x} → {y}"
        else:
            s = shifts[j % len(shifts)] * (-1 if reverse else 1)
            y = (x + s) % 26
            expr = f"({x} + {s}) mod 26 = {y}"
        out.append(alpha[y] if c.isupper() else alpha[y].lower())
        if j < 64:
            steps.append(f"{c} → {out[-1]}  ·  {expr}")
        j += 1
    return result("".join(out), *steps)


for name, key, desc in [
    ("Caesar", "3", "Shift each letter by k places, wrapping at Z. A = 0."),
    (
        "Substitution",
        "QWERTYUIOPASDFGHJKLZXCVBNM",
        "Use a permutation of A–Z as the replacement alphabet.",
    ),
    (
        "Vigenère",
        "LEMON",
        "Repeat the key over letters. Each key letter supplies a shift.",
    ),
    ("Atbash", None, "Reflect letters across the alphabet. y = 25 − x."),
    ("ROT13", None, "A half turn of the alphabet reverses itself."),
    ("Rail Fence", "3", "Write letters in a zigzag and read each rail in order."),
    (
        "Columnar",
        "ZEBRA",
        "Write rows under the key. Read columns in alphabetical order.",
    ),
]:
    register(
        "Classical",
        name,
        desc,
        dict(action=pair, text=TEXT, **({"key": key} if key else {})),
        classical,
    )


def random_bytes(name, count, **p):
    n = integer(count, 1, 4096)
    if not p:
        return result(
            secrets.token_hex(n),
            f"Operating system randomness → {n} bytes → hexadecimal",
        )
    m = integer(p["modulus"], 2, 2**32)
    x, a, c = [integer(p[k], 0, 2**32) for k in ("seed", "multiplier", "increment")]
    vals = []
    steps = []
    for i in range(n):
        y = (x * a + c) % m
        if i < 32:
            steps.append(f"({x} × {a} + {c}) mod {m} = {y}")
        vals.append(str(y))
        x = y
    return result(", ".join(vals), *steps)


register(
    "Streams",
    "LCG",
    "A predictable sequence. Repeat the seed to reproduce it.",
    dict(count="16", seed="7", multiplier="17", increment="43", modulus="256"),
    random_bytes,
)
register(
    "Streams",
    "Secure random",
    "Generate random bytes with Python secrets.",
    dict(count="32"),
    random_bytes,
    MOD,
)

sizes = {
    "XOR": 16,
    "Vernam": 0,
    "One-time pad": 0,
    "RC4": 16,
    "Salsa20": 32,
    "DES": 8,
    "Triple DES": 24,
    "AES-128": 16,
    "AES-192": 24,
    "AES-256": 32,
    "AES-GCM": 32,
}


def symmetric(name, action, text, key, mode=None, **p):
    enc = action == "Encrypt"
    data = text.encode() if enc else raw(text)
    check(data, "Provide a message.")
    size = sizes[name] or len(data)
    check(key or enc, "Provide the decryption key in hexadecimal.")
    if name == "One-time pad" and enc:
        check(not key, "Clear the key. Encryption generates a new pad every time.")
    k = bytes.fromhex(key) if key else secrets.token_bytes(size)
    check(len(k) == size, f"Expected {size} key bytes in hexadecimal.")
    steps = [f"{len(data)} input bytes · {size*8} key bits"]
    prefix = b""
    if name in ("XOR", "Vernam", "One-time pad", "RC4", "Salsa20"):
        if name == "Salsa20":
            prefix = secrets.token_bytes(8) if enc else data[:8]
            if not enc:
                data = data[8:]
            stream = Salsa20.new(key=k, nonce=prefix).encrypt(bytes(len(data)))
        elif name == "RC4":
            stream = ARC4.new(k).encrypt(bytes(len(data)))
        else:
            stream = (k * ((len(data) + size - 1) // size))[: len(data)]
        out = bytes(x ^ y for x, y in zip(data, stream))
        steps.extend(
            f"{x:08b} ⊕ {y:08b} = {x^y:08b}" for x, y in zip(data[:32], stream)
        )
    elif name == "AES-GCM":
        prefix = secrets.token_bytes(12) if enc else data[:12]
        cipher = AES.new(k, AES.MODE_GCM, nonce=prefix)
        if enc:
            out, tag = cipher.encrypt_and_digest(data)
            out += tag
        else:
            check(len(data) > 28, "Missing nonce, message or tag.")
            tag = data[-16:]
            out = cipher.decrypt_and_verify(data[12:-16], tag)
        steps.extend(["Nonce · " + prefix.hex(), "Authentication tag · " + tag.hex()])
    else:
        alg = {"DES": DES, "Triple DES": DES3}.get(name, AES)
        n = alg.block_size
        length = 0 if mode == "ECB" else n // 2 if mode == "CTR" else n
        prefix = secrets.token_bytes(length) if enc else data[:length]
        opts = {} if not length else {"nonce" if mode == "CTR" else "iv": prefix}
        if mode == "CFB":
            opts["segment_size"] = 8 * n
        c = alg.new(k, getattr(alg, "MODE_" + mode), **opts)
        if not enc:
            data = data[length:]
        padded = mode in ("ECB", "CBC")
        if enc and padded:
            data = pad(data, n)
        out = c.encrypt(data) if enc else c.decrypt(data)
        steps.append(f"{mode} · IV / nonce {prefix.hex() or 'none'}")
        steps.extend(
            f"Offset {i} · {data[i:i+n].hex()} → {out[i:i+n].hex()}"
            for i in range(0, min(len(data), n * 16), n)
        )
        if not enc and padded:
            out = unpad(out, n)
    response = result(b64(prefix + out) if enc else out.decode(), *steps, key=k.hex())
    if name.startswith("AES") or name == "DES":
        from .rounds import trace

        response["frames"] = trace(name, k, data, prefix, mode, enc)
        response["mode"] = mode or "GCM"
    return response


for name, size in sizes.items():
    block = name.startswith("AES") or "DES" in name
    fields = dict(action=pair, text=TEXT, key="")
    if block and name != "AES-GCM":
        fields.update(mode=modes)
    desc = (
        f"{size} bytes" if size else "One byte per message byte"
    ) + " in hex. Leave key empty to generate. Ciphertext uses Base64. "
    desc += (
        "Authenticated encryption with a 12-byte nonce."
        if name == "AES-GCM"
        else "No authentication. Use only with practice data."
    )
    register(
        "Block ciphers" if block else "Streams",
        name,
        desc,
        fields,
        symmetric,
        (
            LEG
            if name in ("RC4", "DES", "Triple DES")
            else MOD if name == "AES-GCM" else ED
        ),
    )

digests = {
    s.upper()
    .replace("SHA3_", "SHA3-")
    .replace("SHA2", "SHA-2")
    .replace("SHA5", "SHA-5")
    .replace("SHA384", "SHA-384")
    .replace("SHA1", "SHA-1"): s
    for s in "md5 sha1 sha224 sha256 sha384 sha512 sha3_224 sha3_256 sha3_384 sha3_512".split()
}


def digest(name, text, expected="", key=None, iterations=None, salt="", file="", *, payload=None):
    data = payload if payload is not None else (raw(file) if file else text.encode())
    fill = {}
    if iterations:
        count = integer(iterations, 10000, 1000000)
        check(
            text and (salt or not expected),
            "Enter a practice password and supply the original salt to verify.",
        )
        s = bytes.fromhex(salt) if salt else secrets.token_bytes(16)
        check(16 <= len(s) <= 64, "Use 16–64 bytes of salt.")
        value = hashlib.pbkdf2_hmac("sha256", data, s, count)
        fill["salt"] = s.hex()
    elif key is not None:
        check(key, "Enter the HMAC key.")
        value = hmac.digest(key.encode(), data, digests[name[5:]])
    elif name == "Compare hashes":
        outputs, steps = [], []
        for label, algorithm in digests.items():
            h = hashlib.new(algorithm, data)
            outputs.append(f"{label} · {h.hexdigest()}")
            steps.append(f"{label} → {h.digest_size * 8} bits")
        return result("\n".join(outputs), *steps)
    else:
        value = hashlib.new(digests[name], data).digest()
    out = value.hex()
    if expected:
        out = (
            "Verified"
            if hmac.compare_digest(value, bytes.fromhex(expected))
            else "Mismatch"
        )
    return result(
        out,
        f"{len(data)} bytes → {name} → {len(value)*8} bits",
        *([f"{iterations} iterations"] if iterations else []),
        **fill,
    )


for name in [
    *digests,
    "HMAC-MD5",
    "HMAC-SHA-256",
    "HMAC-SHA-512",
    "PBKDF2",
    "Compare hashes",
]:
    f = {"text": "abc", "file": ""}
    if name != "Compare hashes":
        f["expected"] = ""
    if name.startswith("HMAC"):
        f["key"] = ""
    if name == "PBKDF2":
        f = dict(text="", iterations="600000", salt="", expected="")
    register(
        "Hashing & HMAC",
        name,
        (
            "Derive 32 bytes with SHA-256. Save the salt and iteration count for verification."
            if name == "PBKDF2"
            else (
                "Authenticate bytes using a shared text key."
                if name.startswith("HMAC")
                else "Compute a one-way fingerprint of UTF-8 text or a file. A file takes precedence."
            )
        ),
        f,
        digest,
        LEG if "MD5" in name or name == "SHA-1" else MOD,
    )
