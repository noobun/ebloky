# ruff: noqa
import sys
import os
from pathlib import Path

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "src"))
)

from ebloky import Ebloky  # noqa: E402


def test_get_location_details():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb._Ebloky__getLocationDetails()

    with open("dump/getlocationdetails_eblokymethods_resp.json", "w") as d:
        d.write(str(dump))

    assert type(dump) is not None
    assert type(dump) is dict


def test_get_split_spendings():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb._Ebloky__getSplitSpendings()

    with open("dump/getsplitspendings_eblokymethods_resp.json", "w") as d:
        d.write(str(dump))

    assert type(dump) is not None
    assert type(dump) is dict
