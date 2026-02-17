# ruff: noqa
import sys
import os
from pathlib import Path
from datetime import date

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "src"))
)

from ebloky import Ebloky  # noqa: E402


def test_get_index_timeframe():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb._Ebloky__getIndexTimeframe()

    with open("dump/getindextimeframe_eblokymethods_resp.json", "w") as d:
        d.write(str(dump))

    assert type(dump) is not None
    assert type(dump) is dict


def test_get_index_for_date():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb._Ebloky__getIndexForDate(year=2025, month=10)

    with open("dump/getindexfordate_eblokymethods_resp.json", "w") as d:
        d.write(str(dump))

    assert type(dump) is not None
    assert type(dump) is dict


def test_can_send_index():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))

    dump = eb.canSendIndex(qdate=date(2026, 2, 25))
    assert dump is False

    dump = eb.canSendIndex(qdate=date(2026, 2, 10))
    assert dump is True
