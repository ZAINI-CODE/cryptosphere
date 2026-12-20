import pytest
from sphere import identity
from sphere.core import invoke


@pytest.mark.parametrize(
    "name", ["Lamport", "ECDSA", "DSA", "RSA-PSS", "Hybrid", "RSA-OAEP"]
)
def test_keys(name):
    p = {} if name == "Lamport" else invoke(name, {})["fill"]
    if name in ("Hybrid", "RSA-OAEP"):
        r = invoke(name, dict(p, action="Encrypt"))
        assert (
            invoke(name, dict(p, action="Decrypt", text=r["output"]))["output"]
            == "Meet me at noon"
        )
    else:
        p.update(invoke(name, dict(p, action="Sign"))["fill"])
        assert invoke(name, dict(p, action="Verify"))["output"] == "Verified"
        assert (
            invoke(name, dict(p, action="Verify", text="other"))["output"]
            == "Invalid signature"
        )


@pytest.mark.parametrize("kind", ["P-256", "RSA"])
def test_ca(kind):
    p = dict(kind=kind)
    for action in (
        "Create CA",
        "Create CSR",
        "Issue",
        "Validate",
        "Revoke",
        "Validate",
    ):
        r = invoke("X.509", dict(p, action=action))
        if action == "Validate":
            assert ("Revoked" in r["output"]) == ("crl" in p and bool(p["crl"]))
        p.update(r["fill"])
        p.update(days="30", subject="Leaf")
