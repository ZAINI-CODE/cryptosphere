from sphere import labs
from sphere.core import invoke


def test_chain():
    r = invoke("Proof of work", {})
    assert r["output"].startswith("Valid")
    r = invoke("Proof of work", dict(r["fill"], action="Edit", text="Changed"))
    assert r["output"].startswith("Invalid")


def test_measure():
    for op in ("Hash", "Sign", "Verify", "Encrypt", "Decrypt", "Key generation"):
        for row in invoke("Benchmark", dict(category=op, iterations="2"))["rows"]:
            assert 0 <= row["minimum"] <= row["mean"] <= row["maximum"]
