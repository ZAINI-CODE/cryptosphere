import pytest
from cryptography.exceptions import InvalidSignature
from sphere.core import invoke
from sphere import identity


def run(p, a):
    r = invoke("X.509", dict(p, action=a))
    p.update(r["fill"])
    return r["output"]


def test_path():
    p = {}
    run(p, "Create CA")
    p.update(subject="Faculty", days="90")
    run(p, "Create intermediate")
    p.update(subject="Student", days="7")
    run(p, "Create CSR")
    run(p, "Issue")
    assert "valid" in run(p, "Validate")
    assert "Fingerprint" in run(p, "Inspect")
    wrong = dict(p)
    other = {}
    run(other, "Create CA")
    wrong["authority"] = other["authority"]
    with pytest.raises(InvalidSignature):
        run(wrong, "Validate")
    run(p, "Revoke")
    assert run(p, "Validate") == "Revoked"
    run(p, "Revoke intermediate")
    with pytest.raises(ValueError, match="revoked"):
        run(p, "Validate")
