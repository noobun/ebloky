# ruff: noqa
import sys
import os
from pathlib import Path
from datetime import date
import re

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "src"))
)

from ebloky import Ebloky  # noqa: E402


def test_get_documents_for_month():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb._Ebloky__getDocumentsForMonth(year=2025, month=10)

    with open("dump/getdocumentsformonth_eblokymethods_resp.json", "w") as d:
        d.write(str(dump))

    assert type(dump) is not None
    assert type(dump) is dict


def test_get_months_with_documents():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb._Ebloky__getMonthsWithDocuments()

    with open("dump/getmonthswithdocuments_eblokymethods_resp.json", "w") as d:
        d.write(str(dump))

    assert type(dump) is not None
    assert type(dump) is list


def test_documents_available_for():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    dump = eb.documentsAvailableFor(year=2025, month=10)
    assert dump is True

    dump = eb.documentsAvailableFor(year=2099, month=12)
    assert dump is False


def test_documents_available_for_pattern():
    """Pattern argument should limit availability to matching titles."""
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    # pattern supplied should still return True for 2025/10
    assert eb.documentsAvailableFor(year=2025, month=10, pattern=re.compile(r".*")) is True
    # a restrictive pattern that matches nothing returns False
    assert eb.documentsAvailableFor(year=2025, month=10, pattern=re.compile(r"^nope$")) is False


def test_download_document():
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))
    state = eb._Ebloky__downloadDocument(docid=39197069, path=Path(f"dump/{39197069}.pdf"))
    assert state is True


def test_getDocsInRange():
    """Test downloading documents filtered by date range and compiled regex pattern."""
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))

    # Create temporary download directory
    temp_dir = Path("dump/test_getDocsInRange")

    # Test 1: Download documents with wildcard pattern for October 2025
    pattern = re.compile(r".*")
    result, _, _ = eb.getDocsInRange(
        pattern=pattern,
        start=date(2025, 10, 1),
        end=date(2025, 10, 31),
        out_dir=temp_dir,
    )

    # Verify result is boolean
    assert isinstance(result, bool)
    assert result is True


def test_getDocxInRange_specific_pattern():
    """Test getDocsInRange with a specific document title pattern."""
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))

    temp_dir = Path("dump/test_getDocxInRange_filtered")

    # Test with a specific pattern (case-insensitive for invoice-like documents)
    pattern = re.compile(r".*")
    result, _, _ = eb.getDocsInRange(
        pattern=pattern,
        start=date(2025, 9, 1),
        end=date(2025, 10, 31),
        out_dir=temp_dir,
    )

    assert isinstance(result, bool)
    assert result is True


def test_getDocumentIds_in_range(monkeypatch):
    """Validate that document IDs are returned correctly and respect patterns."""
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))

    # full range should return a non-empty list
    ids = eb.getDocumentIdsInRange(
        start=date(2025, 10, 1),
        end=date(2025, 10, 31),
    )
    assert isinstance(ids, list)
    assert all(isinstance(i, int) for i in ids)
    assert len(ids) > 0

    # restrict with a pattern that matches nothing
    empty = eb.getDocumentIdsInRange(
        start=date(2025, 10, 1),
        end=date(2025, 10, 31),
        pattern=re.compile(r"^nope$"),
    )
    assert empty == []


def test_getDocxInRange_single_month():
    """Test getDocsInRange with a single month range."""
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))

    temp_dir = Path("dump/test_getDocxInRange_single")

    # Test with a single month
    pattern = re.compile(r".*")
    result, _, _ = eb.getDocsInRange(
        pattern=pattern,
        start=date(2025, 10, 1),
        end=date(2025, 10, 31),
        out_dir=temp_dir,
    )

    assert isinstance(result, bool)
    assert result is True


def test_getDocxInRange_no_matches():
    """Test getDocsInRange with a pattern that unlikely matches any documents."""
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))

    temp_dir = Path("dump/test_getDocxInRange_no_matches")

    # Test with a pattern that likely doesn't match anything
    pattern = re.compile(r"XXXXX_NONEXISTENT_PATTERN_XXXXX")
    result, _, _ = eb.getDocsInRange(
        pattern=pattern,
        start=date(2025, 1, 1),
        end=date(2025, 12, 31),
        out_dir=temp_dir,
    )

    # Should still return True (operation completed), just downloaded nothing
    assert isinstance(result, bool)
    assert result is False


def test_getDocxInRange_empty_date_range():
    """Test getDocsInRange with a date range with no available documents."""
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))

    temp_dir = Path("dump/test_getDocxInRange_empty")

    # Test with a historical date range
    pattern = re.compile(r".*")
    result, _, _ = eb.getDocsInRange(
        pattern=pattern,
        start=date(1900, 1, 1),
        end=date(1900, 12, 31),
        out_dir=temp_dir,
    )

    # Should return True (operation completed successfully)
    assert isinstance(result, bool)
    assert result is False


def test_getDocxInRange_invalid_output_dir():
    """Test getDocsInRange handles invalid output directory gracefully."""
    eb = Ebloky()
    eb.loadsession(path=Path(os.path.join(os.path.dirname(__file__), "..", "..", ".cookie.json")))

    # Test with an existing file (not a directory) as output path
    pattern = re.compile(r".*")

    # Create a file first
    test_file = Path("dump/test_file_not_dir.txt")
    test_file.parent.mkdir(parents=True, exist_ok=True)
    test_file.write_text("This is a file, not a directory")

    # This should handle the error gracefully
    result, _, _ = eb.getDocsInRange(
        pattern=pattern,
        start=date(2025, 10, 1),
        end=date(2025, 10, 31),
        out_dir=test_file,
    )

    # Should return False due to the error
    assert isinstance(result, bool)
    assert result is False

    # Cleanup
    test_file.unlink()
