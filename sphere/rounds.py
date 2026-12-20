"""Single-block teaching traces checked against the installed cipher library."""

from Crypto.Cipher import AES, DES


def mul(x, y):
    z = 0
    while y:
        if y & 1:
            z ^= x
        x = (x << 1) ^ (0x11B if x & 128 else 0)
        y >>= 1
    return z


def substitute(x):
    a = 1
    for bit in bin(254)[2:]:
        a = mul(a, a)
        if bit == "1":
            a = mul(a, x)
    y = a ^ 99
    for i in range(1, 5):
        y ^= ((a << i) | (a >> (8 - i))) & 255
    return y


S = bytes(map(substitute, range(256)))
INV = bytes(S.index(i) for i in range(256))


def expand(key):
    b = bytearray(key)
    rc = 1
    n = len(key)
    while len(b) < 16 * (7 + n // 4):
        w = b[-4:]
        if not len(b) % n:
            w = (w[1:] + w[:1]).translate(S)
            w[0] ^= rc
            rc = mul(rc, 2)
        elif n == 32 and len(b) % n == 16:
            w = w.translate(S)
        for x in w:
            b.append(x ^ b[-n])
    return [bytes(b[i : i + 16]) for i in range(0, len(b), 16)]


def mix(state, reverse):
    coef = [14, 11, 13, 9] if reverse else [2, 3, 1, 1]
    out = bytearray(16)
    for i in range(16):
        for j, x in enumerate(coef):
            out[i] ^= mul(x, state[i // 4 * 4 + (i + j) % 4])
    return bytes(out)


def aes(block, key, reverse=False):
    keys = expand(key)
    last = len(keys) - 1
    state = block
    frames = []
    for i in (range(last, -1, -1) if reverse else range(last + 1)):
        frame = {"round": i, "Input": state.hex(), "Expanded key": keys[i].hex()}
        if reverse and i != last:
            state = bytes(state[(j - 4 * (j % 4)) % 16] for j in range(16))
            frame["InvShiftRows"] = state.hex()
            state = state.translate(INV)
            frame["InvSubBytes"] = state.hex()
        if not reverse and i:
            state = state.translate(S)
            frame["SubBytes"] = state.hex()
            state = bytes(state[(j + 4 * (j % 4)) % 16] for j in range(16))
            frame["ShiftRows"] = state.hex()
            if i != last:
                state = mix(state, False)
                frame["MixColumns"] = state.hex()
        state = bytes(x ^ y for x, y in zip(state, keys[i]))
        frame["AddRoundKey"] = state.hex()
        if reverse and 0 < i < last:
            state = mix(state, True)
            frame["InvMixColumns"] = state.hex()
        frames.append(frame)
    verify(AES, key, block, reverse, state)
    return frames


def verify(alg, key, block, reverse, state):
    cipher = alg.new(key, alg.MODE_ECB)
    if (cipher.decrypt if reverse else cipher.encrypt)(block) != state:
        raise RuntimeError("Trace verification failed")


IP = [n - 8 * j for n in (58, 60, 62, 64, 57, 59, 61, 63) for j in range(8)]
FP = [IP.index(i) + 1 for i in range(1, 65)]
PC1 = [
    57,
    49,
    41,
    33,
    25,
    17,
    9,
    1,
    58,
    50,
    42,
    34,
    26,
    18,
    10,
    2,
    59,
    51,
    43,
    35,
    27,
    19,
    11,
    3,
    60,
    52,
    44,
    36,
    63,
    55,
    47,
    39,
    31,
    23,
    15,
    7,
    62,
    54,
    46,
    38,
    30,
    22,
    14,
    6,
    61,
    53,
    45,
    37,
    29,
    21,
    13,
    5,
    28,
    20,
    12,
    4,
]
PC2 = [
    14,
    17,
    11,
    24,
    1,
    5,
    3,
    28,
    15,
    6,
    21,
    10,
    23,
    19,
    12,
    4,
    26,
    8,
    16,
    7,
    27,
    20,
    13,
    2,
    41,
    52,
    31,
    37,
    47,
    55,
    30,
    40,
    51,
    45,
    33,
    48,
    44,
    49,
    39,
    56,
    34,
    53,
    46,
    42,
    50,
    36,
    29,
    32,
]
E = [(4 * i + j - 1) % 32 + 1 for i in range(8) for j in range(6)]
P = [
    16,
    7,
    20,
    21,
    29,
    12,
    28,
    17,
    1,
    15,
    23,
    26,
    5,
    18,
    31,
    10,
    2,
    8,
    24,
    14,
    32,
    27,
    3,
    9,
    19,
    13,
    30,
    6,
    22,
    11,
    4,
    25,
]
BOX = [
    "e4d12fb83a6c5907" + "0f74e2d1a6cb9538" + "41e8d62bfc973a50" + "fc8249175b3ea06d",
    "f18e6b34972dc05a" + "3d47f28ec01a69b5" + "0e7ba4d158c6932f" + "d8a13f42b67c05e9",
    "a09e63f51dc7b428" + "d709346a285ecbf1" + "d6498f30b12c5ae7" + "1ad069874fe3b52c",
    "7de3069a1285bc4f" + "d8b56f03472c1ae9" + "a690cb7df13e5284" + "3f06a1d8945bc72e",
    "2c417ab6853fd0e9" + "eb2c47d150fa3986" + "421bad78f9c5630e" + "b8c71e2d6f09a453",
    "c1af92680d34e75b" + "af427c9561de0b38" + "9ef528c3704a1db6" + "432c95fabe17608d",
    "4b2ef08d3c975a61" + "d0b7491ae35c2f86" + "14bdc37eaf680592" + "6bd814a7950fe23c",
    "d2846fb1a93e50c7" + "1fd8a374c56b0e92" + "7b419ce206adf358" + "21e74a8dfc90356b",
]


def perm(x, n, table):
    r = 0
    for i in table:
        r = r * 2 + ((x >> (n - i)) & 1)
    return r


def des(block, key, reverse=False):
    c, d = divmod(perm(int.from_bytes(key, "big"), 64, PC1), 1 << 28)
    keys = []
    for i in range(1, 17):
        s = 1 if i in (1, 2, 9, 16) else 2
        c, d = [((v << s) | (v >> (28 - s))) & 0xFFFFFFF for v in (c, d)]
        keys.append((i, c, d, perm(c << 28 | d, 56, PC2)))
    a = perm(int.from_bytes(block, "big"), 64, IP)
    l, r = divmod(a, 1 << 32)
    frames = [{"round": 0, "Input": block.hex(), "Initial permutation": f"{a:016x}"}]
    for i, c, d, k in (keys[::-1] if reverse else keys):
        expanded = perm(r, 32, E)
        x = expanded ^ k
        value = 0
        for j, box in enumerate(BOX):
            z = x >> (42 - 6 * j) & 63
            value = value * 16 + int(box[(z & 32) + (z & 1) * 16 + ((z >> 1) & 15)], 16)
        f = perm(value, 32, P)
        l, r = r, l ^ f
        frames.append(
            {
                "round": i,
                "C and D": f"{c:07x}{d:07x}",
                "Round key": f"{k:012x}",
                "Expansion": f"{expanded:012x}",
                "Key XOR": f"{x:012x}",
                "S-boxes": f"{value:08x}",
                "Permutation P": f"{f:08x}",
                "Left": f"{l:08x}",
                "Right": f"{r:08x}",
            }
        )
    out = perm(r << 32 | l, 64, FP).to_bytes(8, "big")
    frames.append(
        {"round": 17, "Swap": f"{r:08x}{l:08x}", "Final permutation": out.hex()}
    )
    verify(DES, key, block, reverse, out)
    return frames


def trace(name, key, data, prefix, mode, enc):
    n = 8 if name == "DES" else 16
    block = data[:n]
    reverse = not enc and mode in ("ECB", "CBC")
    if mode == "CBC" and enc:
        block = bytes(x ^ y for x, y in zip(block, prefix))
    if mode in ("CFB", "OFB", "CTR"):
        block = prefix.ljust(n, b"\0")
    if name == "AES-GCM":
        block = prefix + b"\0\0\0\2"
    return (des if n == 8 else aes)(block, key, reverse)
