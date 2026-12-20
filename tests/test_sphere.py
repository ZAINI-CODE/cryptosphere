import pytest
from sphere.core import invoke, catalog, InputError


@pytest.mark.parametrize(
    "name",
    [
        n
        for n, c in catalog.items()
        if c["group"] in ("Classical", "Streams", "Block ciphers")
        and "action" in c["fields"]
    ],
)
def test_reversible(name):
    for mode in catalog[name]["fields"].get("mode", [""]):
        p = dict(text="Hello é 🔐!", mode=mode)
        r = invoke(name, p)
        assert (
            invoke(
                name, dict(action="Decrypt", text=r["output"], mode=mode, **r["fill"])
            )["output"]
            == p["text"]
        )


def test_vectors():
    assert (
        invoke("SHA-256", {})["output"]
        == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )
    assert invoke("Vigenère", {"text": "ATTACKATDAWN"})["output"] == "LXFOPVEFRNHR"
    with pytest.raises(InputError):
        invoke("One-time pad", {"key": "00"})
    with pytest.raises(ValueError):
        invoke("AES-GCM", {"action": "Decrypt", "key": "00" * 32, "text": "A" * 44})
