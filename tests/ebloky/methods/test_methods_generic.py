# ruff: noqa
import sys
import os
from pathlib import Path

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "src"))
)

from ebloky import Ebloky  # noqa: E402


def test_get_location_data():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb._Ebloky__getLocationData()

    with open("dump/getlocationdata_eblokymethods_resp.json", "w") as d:
        d.write(str(dump))

    assert type(dump) is not None
    assert type(dump) is list
    assert len(dump) > 0
