# ruff: noqa
import sys
import os

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "src"))
)

from ebloky import Ebloky  # noqa: E402

ENV = None


def test_init():
    """Ensure Ebloky object can be instantiated."""
    eb = Ebloky()
    assert type(eb) is Ebloky


def test_basic_auth():
    eb = Ebloky()

    assert eb.login(username="", passw="") is True


def test_get_cooky_token():
    eb = Ebloky()

    assert eb.login(username="", passw="") is True
    COOKIE = eb.dumptoken()

    assert COOKIE is not None
