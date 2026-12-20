from sphere import arithmetic, identity, labs
from sphere.core import catalog, invoke
import pytest


@pytest.mark.parametrize("name", list(catalog))
def test_catalog_execution(name):
    params = {}
    if name.startswith("HMAC"):
        params["key"] = "lesson"
    if name == "PBKDF2":
        params["text"] = "practice"
    result = invoke(name, params)
    assert result["output"] and result["steps"]


def test_reference_values():
    assert (
        invoke("HMAC-SHA-256", dict(key="Jefe", text="what do ya want for nothing?"))[
            "output"
        ]
        == "5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843"
    )
    assert (
        invoke("SHA3-256", dict(text="abc"))["output"]
        == "3a985da74fe225b2045c172d6bd390bd855f086e3e9d525b46bfe24511431532"
    )
    assert invoke("Finite field", dict(action="Multiply", scalar="19"))["output"] == "∞"
    assert invoke("Power", dict(a="4", b="13", modulus="497"))["output"] == "445"
