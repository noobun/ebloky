# ruff: noqa
import sys
import os
from pathlib import Path

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "src"))
)

from ebloky import Ebloky  # noqa: E402


def test_get_all_payments_recipes():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb._Ebloky__getAllPaymentsRecipes()

    with open("dump/getallpaymentsrecipes_eblokymethods_resp.json", "w") as d:
        d.write(str(dump))

    assert type(dump) is not None
    assert type(dump) is dict


def test_get_all_liabilities():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb._Ebloky__getAllLiabilities()

    with open("dump/getallliabilities_eblokymethods_resp.json", "w") as d:
        d.write(str(dump))

    assert type(dump) is not None
    assert type(dump) is dict


def test_get_payment_recipe():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb.getPaymentRecipe(year=2025, month=10)

    with open("dump/getpaymentrecipe_eblokymethods_resp.json", "w") as d:
        d.write(str(dump))

    assert type(dump) is not None
    assert type(dump) is list
    assert len(dump) > 0


def test_get_payment_recipe_failed():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb.getPaymentRecipe(year=2099, month=10)

    assert type(dump) is not None
    assert type(dump) is list
    assert len(dump) == 0


def test_get_liabilities():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb.getLiabilities(year=2025, month=10)

    with open("dump/getliabilities_eblokymethods_resp.json", "w") as d:
        d.write(str(dump))

    assert type(dump) is not None
    assert type(dump) is list
    assert len(dump) > 0


def test_get_liabilities_failed():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb.getLiabilities(year=2099, month=10)

    assert type(dump) is not None
    assert type(dump) is list
    assert len(dump) == 0
