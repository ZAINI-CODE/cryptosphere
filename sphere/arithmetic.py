"""Small, bounded arithmetic for classroom demonstrations."""

from math import gcd
from secrets import randbelow
from Crypto.Util.number import isPrime, getPrime
from .core import register, integer, check, result, pair


def euclid(a, b):
    x, y, u, v = 1, 0, 0, 1
    steps = []
    while b:
        q, r = divmod(a, b)
        steps.append(f"{a} = {q} × {b} + {r}")
        a, b, x, y, u, v = b, r, u, v, x - q * u, y - q * v
    return a, x, y, steps


def calculate(name, **p):
    a, b, m = [integer(p.get(k, "1"), 0, 1000000) for k in ("a", "b", "modulus")]
    check(m > 0, "Modulus must be positive.")
    if name == "Generate prime":
        bits = integer(p["bits"], 3, 128)
        return result(getPrime(bits), f"Generate a {bits}-bit probable prime")
    if name == "Test prime":
        return result(isPrime(a), f"Test {a} with PyCryptodome")
    if name == "Totient":
        check(a > 0)
        n = t = a
        steps = []
        for i in range(2, a + 1):
            if n == 1:
                break
            if n % i == 0:
                t -= t // i
                steps.append(f"Factor {i} · multiply by (1 − 1/{i}) → {t}")
                while n % i == 0:
                    n //= i
        return result(t, *steps)
    if name == "CRT":
        n = integer(p["second modulus"], 2)
        check(m > 1 and gcd(m, n) == 1, "Use coprime moduli greater than one.")
        k = (b - a) * pow(m, -1, n) % n
        return result(
            (a + m * k) % (m * n),
            f"x ≡ {a} mod {m} · x ≡ {b} mod {n}",
            f"k = ({b} − {a}) × {m}⁻¹ mod {n} = {k}",
            f"x = {a} + {m}k mod {m*n}",
        )
    if name in ("GCD", "Extended Euclid", "Modular inverse"):
        if name == "Modular inverse":
            b = m
        check(a or b)
        d, x, y, steps = euclid(a, b)
        steps.append(f"{a} × {x} + {b} × {y} = {d}")
        if name == "Modular inverse":
            check(d == 1 and m > 1, "No inverse. Use coprime values and modulus > 1.")
            return result(x % m, *steps)
        return result(d if name == "GCD" else f"gcd = {d}, x = {x}, y = {y}", *steps)
    if name == "Fermat":
        check(isPrime(m) and a % m, "Use prime modulus and nonzero residue.")
        b = m - 1
    if name in ("Power", "Fermat"):
        steps = []
        r = 1 % m
        for bit in bin(b)[2:]:
            r = r * r * (a if bit == "1" else 1) % m
            steps.append(
                f"Bit {bit} · square"
                + (f" and multiply by {a}" if bit == "1" else "")
                + f" mod {m} → {r}"
            )
        return result(r, *steps)
    op, value = {
        "Add": ("+", a + b),
        "Subtract": ("−", a - b),
        "Multiply": ("×", a * b),
    }[name]
    return result(value % m, f"{a} {op} {b} = {value}", f"{value} mod {m} = {value%m}")


for n, keys, desc in [
    ("Add", "abm", "(a + b) mod m"),
    ("Subtract", "abm", "(a − b) mod m"),
    ("Multiply", "abm", "ab mod m"),
    ("Power", "abm", "aᵇ mod m by binary exponentiation"),
    ("GCD", "ab", "Euclid’s algorithm by repeated division"),
    ("Extended Euclid", "ab", "Find x, y such that ax + by = gcd(a,b)"),
    ("Modular inverse", "am", "Find x with ax ≡ 1 mod m"),
    ("Generate prime", "s", "Select a probable prime by bit length"),
    ("Test prime", "a", "Check a positive integer for primality"),
    ("Fermat", "am", "For prime m and a coprime to m, aᵐ⁻¹ ≡ 1 mod m"),
    ("Totient", "a", "Count integers coprime to a from 1 through a"),
    ("CRT", "abmn", "Combine two congruences with coprime moduli"),
]:
    register(
        "Mathematics",
        n,
        desc,
        {
            k: v
            for i, (k, v) in zip(
                "abmsn",
                dict(
                    a="17", b="5", modulus="23", bits="16", **{"second modulus": "7"}
                ).items(),
            )
            if i in keys
        },
        calculate,
    )


def exchange(name, prime, generator, **p):
    m = integer(prime, 5, 65521)
    g = integer(generator, 2, m - 2)
    check(
        isPrime(m) and isPrime((m - 1) // 2) and pow(g, (m - 1) // 2, m) != 1,
        "Choose a safe prime and a full-order generator, e.g. 23 and 5.",
    )

    def private():
        return 2 + randbelow(m - 3)

    if not p:
        a, b = private(), private()
        A, B = pow(g, a, m), pow(g, b, m)
        s = pow(B, a, m)
        t = pow(A, b, m)
        return result(
            f"Shared value {s} · match = {s==t}",
            f"Alice → {g}^{a} mod {m} = {A}",
            f"Bob → {g}^{b} mod {m} = {B}",
            f"{B}^{a} ≡ {A}^{b} ≡ {s} mod {m}",
        )
    a = integer(p["secret"], 2, m - 2) if p["secret"] else private()
    h = pow(g, a, m)
    if p["action"] == "Encrypt":
        x = integer(p["text"], 1, m - 1)
        r = private()
        u = pow(g, r, m)
        v = x * pow(h, r, m) % m
        return result(
            f"{u},{v}",
            f"Public value = {g}^{a} mod {m} = {h}",
            f"Fresh exponent {r} → {u}",
            f"{x} × {h}^{r} mod {m} = {v}",
            secret=str(a),
        )
    check(p["secret"], "Enter the original secret.")
    u, v = [integer(i.strip(), 1, m - 1) for i in p["text"].split(",")]
    s = pow(u, a, m)
    return result(
        v * pow(s, -1, m) % m, f"s = {u}^{a} mod {m} = {s}", f"{v} × s⁻¹ mod {m}"
    )


register(
    "Key distribution",
    "Diffie-Hellman",
    "Compare both parties’ calculations. Authenticate the peer separately.",
    dict(prime="23", generator="5"),
    exchange,
)
register(
    "Asymmetric",
    "ElGamal",
    "Encrypt a nonzero residue. Leave secret blank for a fresh key. Small groups are for arithmetic only.",
    dict(action=pair, prime="23", generator="5", secret="", text="12"),
    exchange,
)


def rsa_math(name, action, p, q, e, text):
    p, q, e = [integer(i, 3, 65535) for i in (p, q, e)]
    check(isPrime(p) and isPrime(q) and p != q, "Choose two distinct primes.")
    m = p * q
    t = (p - 1) * (q - 1)
    check(e < t and gcd(e, t) == 1, "Choose e below φ and coprime to it.")
    d = pow(e, -1, t)
    x = integer(text, 0, m - 1)
    k = e if action == "Encrypt" else d
    return result(
        pow(x, k, m),
        f"n = {p} × {q} = {m}",
        f"φ = {t}",
        f"d = {e}⁻¹ mod {t} = {d}",
        f"{x}^{k} mod {m}",
    )


register(
    "Asymmetric",
    "Textbook RSA",
    "Integer arithmetic only. Use OAEP for messages.",
    dict(action=pair, p="61", q="53", e="17", text="65"),
    rsa_math,
)


def curve(name, action, prime, a, b, point, **params):
    m = integer(prime, 5, 251)
    a = integer(a) % m
    b = integer(b) % m
    check(
        isPrime(m) and (4 * a**3 + 27 * b * b) % m,
        "Choose a prime and nonsingular curve.",
    )
    points = [
        (x, y)
        for x in range(m)
        for y in range(m)
        if (y * y - x**3 - a * x - b) % m == 0
    ]

    def read(v):
        if v == "∞":
            return None
        pt = tuple(integer(i.strip(), 0, m - 1) for i in v.split(","))
        check(pt in points, "Point must be on the curve. Use x,y or ∞.")
        return pt

    steps = []

    def add(P, Q):
        if P is None:
            return Q
        if Q is None:
            return P
        x, y = P
        u, v = Q
        if x == u and (y + v) % m == 0:
            steps.append(f"{P} + {Q} → ∞")
            return None
        k = (
            (3 * x * x + a) * pow(2 * y, -1, m)
            if P == Q
            else (v - y) * pow(u - x, -1, m)
        ) % m
        X = (k * k - x - u) % m
        Y = (k * (x - X) - y) % m
        steps.append(f"{P} + {Q} · slope {k} → ({X}, {Y})")
        return X, Y

    P = read(point)
    if action == "Multiply":
        R = None
        for bit in bin(integer(params["scalar"], 0, 65535))[2:]:
            R = add(R, R)
            if bit == "1":
                R = add(R, P)
    else:
        R = add(P, P if action == "Double" else read(params["second point"]))
    return dict(
        **result(R or "∞", f"{len(points)} affine points + ∞", *steps),
        points=points,
        modulus=m,
        selected=R,
    )


register(
    "Elliptic curves",
    "Finite field",
    "y² ≡ x³ + ax + b mod p. Only discrete solutions appear.",
    dict(
        action=["Add", "Double", "Multiply"],
        prime="17",
        a="2",
        b="2",
        point="5,1",
        scalar="3",
        **{"second point": "6,3"},
    ),
    curve,
)
