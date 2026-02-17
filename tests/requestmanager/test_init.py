# ruff: noqa
import sys
import os
import json
import pytest

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "src"))
)

negresp = {
    "1": {
        "status": "nologin"
    }
}

whitelisted_methods = [
    "AjaxGetHomeAp",
    "AjaxGetHomeApInfo",
    "AjaxGetHomeStat",
    "AjaxGetPereteSubjects",
    "AjaxGetPereteRaspunsuri",
    "AjaxGetAvizierDoc",
    "AjaxGetAvizierLuni",
    "AjaxGetAccesBlocScara",
    "AjaxGetIndexContoare",
    "AjaxGetIndexLuni",
    "AjaxGetPlatiAp",
    "AjaxGetPlatiChitanteToti",
    "AjaxGetPlatiDatoriiToti",
    "AjaxGetPlatiDatorii",
    "AjaxGetPlatiChitante"
]

from ebloky import RequestManager  # noqa: E402

with open(os.path.join(os.path.dirname(__file__), "..", ".cookie.json"), "r") as c:
    ENV = json.load(c)

with open(os.path.join(os.path.dirname(__file__), "..", ".cust.json"), "r") as c:
    CUST = json.load(c)


def test_init():
    """Ensure Ebloky object can be instantiated."""
    rm = RequestManager()
    assert type(rm) is RequestManager


def test_request_cap_0():
    """Ensure req cap works."""
    rm = RequestManager(cap=0)
    req = rm.forgeRequest("AjaxGetHomeAp", ENV, CUST)
    (status_code, text) = rm.executeRequest(req)
    assert status_code is None
    assert text is None


def test_request_cap_1():
    """Ensure req cap works."""
    rm = RequestManager(cap=1)

    assert rm.getRemainingRequest() == 1
    req = rm.forgeRequest("AjaxGetHomeAp", ENV, CUST)
    (status_code, text) = rm.executeRequest(req)
    assert status_code == 200
    assert text is not None
    assert not (text == negresp)

    assert rm.getRemainingRequest() == 0
    (status_code, text) = rm.executeRequest(req)
    assert status_code is None
    assert text is None


@pytest.mark.parametrize(
    "method",
    whitelisted_methods,
    ids=lambda p: p
)
def test_forgeRequest(method):
    """Ensure Ebloky object can be instantiated."""
    rm = RequestManager()
    req = rm.forgeRequest(method, ENV, CUST)
    # print(req)
    assert type(req) is not None


# @pytest.mark.dependency(depends=["test_forgeRequest"])
@pytest.mark.parametrize(
    "method",
    whitelisted_methods,
    ids=lambda p: p
)
def test_executeRequest(method):
    """Ensure Ebloky object can be instantiated."""
    rm = RequestManager()
    req = rm.forgeRequest(method, ENV, CUST)
    (status_code, text) = rm.executeRequest(req)
    with open(f"dump/{method}_executeRequest_resp.json", "w") as d:
        d.write(str(text))
    assert status_code == 200
    assert text is not None
    assert not (text == negresp)
