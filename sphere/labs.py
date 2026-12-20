"""Bounded experiments and measurements on generated data."""

import hashlib, json, secrets, statistics, time
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.exceptions import InvalidTag
from .identity import generate, sha, pss
from .core import result, check, register, integer, TEXT, MOD


@dataclass
class Block:
    index: int
    data: str
    previous: str
    timestamp: str
    difficulty: int
    nonce: int = 0
    digest: str = ""
    ms: float = 0

    def hash(self):
        fields = [
            self.index,
            self.data,
            self.previous,
            self.timestamp,
            self.difficulty,
            self.nonce,
        ]
        return hashlib.sha256(
            json.dumps(fields, separators=(",", ":")).encode()
        ).hexdigest()


class Blockchain:
    def __init__(self, records):
        check(type(records) == list and len(records) <= 32, "Use up to 32 blocks.")
        self.blocks = [Block(**r) for r in records]

    def mine(self, text, d):
        check(
            len(self.blocks) < 32 and 0 < len(text) <= 256,
            "Limit 32 blocks and 256 characters per block.",
        )
        b = Block(
            len(self.blocks),
            text,
            self.blocks[-1].digest if self.blocks else "0" * 64,
            datetime.now(timezone.utc).isoformat(),
            d,
        )
        start = time.perf_counter()
        for i in range(50000):
            b.nonce = i
            b.digest = b.hash()
            if b.digest.startswith("0" * d):
                b.ms = round((time.perf_counter() - start) * 1000, 4)
                self.blocks.append(b)
                return
        check(False, "Mining budget reached. Retry or lower difficulty.")

    def validate(self):
        prev = "0" * 64
        valid = True
        steps = []
        for i, b in enumerate(self.blocks):
            ok = (
                b.index == i
                and b.previous == prev
                and type(b.difficulty) == int
                and 1 <= b.difficulty <= 3
                and b.digest == b.hash()
                and b.digest.startswith("0" * b.difficulty)
            )
            valid = valid and ok
            steps.append(
                f"Block {i} · "
                + ("valid" if valid else "invalid ancestry or digest")
                + f" · {b.digest}"
            )
            prev = b.digest
        return valid, steps


def chain(name, action, text, difficulty, chain, index):
    c = Blockchain(json.loads(chain))
    if action == "Mine":
        check(c.validate()[0], "Restore a valid chain before mining.")
        if not c.blocks:
            c.mine("Genesis", 1)
        c.mine(text, integer(difficulty, 1, 3))
    check(c.blocks, "Mine the first block to begin.")
    if action == "Edit":
        c.blocks[integer(index, 0, len(c.blocks) - 1)].data = text
    valid, steps = c.validate()
    records = [asdict(b) for b in c.blocks]
    return result(
        ("Valid" if valid else "Invalid") + " chain\n" + json.dumps(records, indent=2),
        *steps,
        chain=json.dumps(records),
    )


register(
    "Blockchain",
    "Proof of work",
    "Mine a short SHA-256 chain. Edit a fictional record, then validate each link. Difficulty counts leading zero hex digits.",
    dict(
        action=["Mine", "Edit", "Validate"],
        text="Lab entry",
        difficulty=["2", "1", "3"],
        index="1",
        chain="[]",
    ),
    chain,
)


def consensus(name, rounds, share):
    rounds = integer(rounds, 1, 500)
    share = integer(share, 0, 100)
    a = b = 0
    steps = []
    for i in range(rounds):
        if secrets.randbelow(100) < share:
            a += 16
        else:
            b += 16
        if i < 20 or i == rounds - 1:
            steps.append(f"Round {i+1} · A {a} / B {b}")
    return result(
        f"Work A = {a} · B = {b} · "
        + ("tie" if a == b else ("A" if a > b else "B") + " leads"),
        *steps,
    )


register(
    "Blockchain",
    "Consensus",
    "Two isolated groups extend competing branches. A’s share (%) is its chance of producing each block. Each block contributes 16 work units. Compare totals at reconnection. This simplified model omits propagation.",
    dict(rounds="50", share="50"),
    consensus,
)


def experiment(name, text, **p):
    a = text.encode()
    b = p.get("comparison", "").encode()
    if name == "Digest comparison":
        x, y = [hashlib.sha256(t).digest() for t in (a, b)]
        bits = [(i ^ j).bit_count() for i, j in zip(x, y)]
        return result(
            f"{sum(bits)} / 256 bits differ",
            x.hex(),
            y.hex(),
            *[f"Byte {i} · {n} changed bits" for i, n in enumerate(bits)],
        )
    if name == "Tag verification":
        k = secrets.token_bytes(32)
        nonce = secrets.token_bytes(12)
        cipher = AESGCM(k)
        ct = cipher.encrypt(nonce, a, None)
        check(cipher.decrypt(nonce, ct, None) == a)
        try:
            cipher.decrypt(nonce, ct[:-1] + bytes([ct[-1] ^ 1]), None)
        except InvalidTag:
            return result(
                "Modified tag rejected",
                "Encrypt → authenticate original → accepted",
                "Change one tag bit → verification failed",
            )
        raise RuntimeError()
    if name == "Password verification":
        salt = secrets.token_bytes(16)
        steps = []
        for n in (10000, 50000, 200000):
            start = time.perf_counter_ns()
            x = hashlib.pbkdf2_hmac("sha256", a, salt, n)
            steps.append(
                f"{n} iterations · {(time.perf_counter_ns()-start)/1e6:.3f} ms"
            )
        return result(
            (
                "Match"
                if secrets.compare_digest(x, hashlib.pbkdf2_hmac("sha256", b, salt, n))
                else "Mismatch"
            ),
            *steps,
        )


register(
    "Experiments",
    "Digest comparison",
    "Compare two SHA-256 outputs byte by byte. The count describes only this pair.",
    dict(text="Lab", comparison="lab"),
    experiment,
)
register(
    "Experiments",
    "Tag verification",
    "Check that authenticated decryption rejects a changed tag. Discard unauthenticated output.",
    dict(text=TEXT),
    experiment,
)
register(
    "Experiments",
    "Password verification",
    "Compare PBKDF2 timings and verify a second practice string. Use fictional values.",
    dict(text="sample", comparison="sample!"),
    experiment,
)


def bench(name, category, iterations, size):
    n = integer(iterations, 1, 25)
    data = secrets.token_bytes(integer(size, 1, 65536))
    if category == "Key generation":
        check(n <= 5, "Choose at most five key pairs per type.")
        tasks = {k: (lambda k=k: generate(k)) for k in ["RSA", "P-256"]}
    elif category == "Hash":
        tasks = {
            k: (lambda k=k: hashlib.new(k, data).digest())
            for k in ["sha256", "sha512", "sha3_256"]
        }
    elif category in ("Encrypt", "Decrypt"):
        tasks = {}
        for bits in (128, 192, 256):
            c = AESGCM(AESGCM.generate_key(bits))
            iv = secrets.token_bytes(12)
            ct = c.encrypt(iv, data, None)
            tasks[f"AES-{bits}-GCM"] = (
                (lambda c=c: c.encrypt(secrets.token_bytes(12), data, None))
                if category == "Encrypt"
                else (lambda c=c, ct=ct, iv=iv: c.decrypt(iv, ct, None))
            )
    else:
        tasks = {}
        for kind, params in [("RSA-PSS", (pss, sha)), ("ECDSA", (ec.ECDSA(sha),))]:
            k = generate(kind)
            pub = k.public_key()
            sig = k.sign(data, *params)
            tasks[kind] = (
                (lambda k=k, params=params: k.sign(data, *params))
                if category == "Sign"
                else (
                    lambda pub=pub, sig=sig, params=params: pub.verify(
                        sig, data, *params
                    )
                )
            )
    rows = []
    for label, fn in tasks.items():
        samples = []
        for _ in range(n):
            start = time.perf_counter_ns()
            out = fn()
            samples.append((time.perf_counter_ns() - start) / 1e6)
        mean = statistics.mean(samples)
        rows.append(
            dict(
                algorithm=label,
                operation=category,
                runs=n,
                bytes=0 if category == "Key generation" else len(data),
                minimum=min(samples),
                mean=mean,
                median=statistics.median(samples),
                maximum=max(samples),
                output=len(out) if isinstance(out, bytes) else None,
                MiBs=(
                    len(data) / 1048.576 / mean
                    if category in ("Hash", "Encrypt", "Decrypt") and mean
                    else None
                ),
                samples=samples,
            )
        )
    return dict(
        **result(
            category + " · milliseconds",
            *[f"{r['algorithm']} · {r['mean']:.6f} ms mean" for r in rows],
        ),
        rows=rows,
    )


register(
    "Performance",
    "Benchmark",
    "Compare the same operation on generated bytes. Timings exclude setup except fresh encryption nonces. Key generation uses no payload. Local load affects short runs.",
    dict(
        category=["Hash", "Encrypt", "Decrypt", "Sign", "Verify", "Key generation"],
        iterations="5",
        size="1024",
    ),
    bench,
    MOD,
)
