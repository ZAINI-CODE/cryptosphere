from sphere import arithmetic
from sphere.core import invoke


def test_math():
    for name, v in {
        "Add": "22",
        "Subtract": "12",
        "Multiply": "16",
        "GCD": "1",
        "Modular inverse": "19",
        "Totient": "16",
        "CRT": "40",
        "Fermat": "1",
        "Textbook RSA": "2790",
        "Finite field": "(10, 6)",
    }.items():
        assert invoke(name, {})["output"] == v
    r = invoke("ElGamal", {})
    assert (
        invoke("ElGamal", dict(action="Decrypt", text=r["output"], **r["fill"]))[
            "output"
        ]
        == "12"
    )
    assert invoke("Finite field", {"second point": "5,16"})["output"] == "∞"
