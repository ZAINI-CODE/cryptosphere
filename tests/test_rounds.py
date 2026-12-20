import pytest
from sphere.rounds import aes, des
from sphere.core import invoke


@pytest.mark.parametrize(
    "size,expected",
    [
        (16, "69c4e0d86a7b0430d8cdb78070b4c55a"),
        (24, "dda97ca4864cdfe06eaf70a0ec0d7191"),
        (32, "8ea2b7ca516745bfeafc49904b496089"),
    ],
)
def test_aes(size, expected):
    block = bytes.fromhex("00112233445566778899aabbccddeeff")
    k = bytes(range(size))
    f = aes(block, k)
    assert f[1]["MixColumns"] == "5f72641557f5bc92f7be3b291db9f91a"
    assert f[-1]["AddRoundKey"] == expected
    assert aes(bytes.fromhex(expected), k, True)[-1]["AddRoundKey"] == block.hex()


def test_des():
    b = bytes.fromhex("0123456789abcdef")
    k = bytes.fromhex("133457799bbcdff1")
    f = des(b, k)
    assert f[1]["Round key"] == "1b02effc7072"
    assert f[1]["Right"] == "ef4a6544"
    assert f[-1]["Final permutation"] == "85e813540f0ab405"
    assert (
        des(bytes.fromhex("85e813540f0ab405"), k, True)[-1]["Final permutation"]
        == b.hex()
    )


def test_gcm_counter():
    r = invoke("AES-GCM", {"text": "a"})
    assert r["frames"][0]["Input"].endswith("00000002")
