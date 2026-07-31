"""Tests for the JSON storage layer."""

import json
from pathlib import Path

import pytest

from src.storage import JSONStorage


@pytest.fixture
def storage_path(tmp_path: Path) -> Path:
    """Provide a temporary, isolated JSON file path for each test."""
    return tmp_path / "expenses.json"


def test_creates_file_if_missing(storage_path: Path) -> None:
    """The storage file should be created automatically if it doesn't exist."""
    assert not storage_path.exists()

    JSONStorage(file_path=storage_path)

    assert storage_path.exists()
    assert json.loads(storage_path.read_text()) == []


def test_read_all_returns_empty_list_for_new_file(storage_path: Path) -> None:
    """A freshly created storage file should contain an empty list."""
    storage = JSONStorage(file_path=storage_path)
    assert storage.read_all() == []


def test_write_all_then_read_all_round_trip(storage_path: Path) -> None:
    """Data written to storage should be readable back unchanged."""
    storage = JSONStorage(file_path=storage_path)
    records = [{"id": "1", "title": "Coffee", "amount": 4.5, "category": "Food", "date": "2026-07-01"}]

    storage.write_all(records)

    assert storage.read_all() == records


def test_read_all_handles_pre_existing_empty_file(storage_path: Path) -> None:
    """An empty (zero-byte) file should be treated as an empty dataset, not an error."""
    storage_path.write_text("")

    storage = JSONStorage(file_path=storage_path)

    assert storage.read_all() == []
