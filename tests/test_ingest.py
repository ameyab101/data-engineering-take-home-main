import pytest
import requests
import json
from unittest.mock import patch
from src.ingest import fetch_recent_changes, ingest_data

def test_fetch_recent_changes_valid():
    with patch("requests.get") as mock_get:
        mock_get.return_value.json.return_value = [
            {"kind": "add-book", "timestamp": "2023-12-01T00:00:00Z", "changes": [{"key": "/books/OL123M"}]},
            {"kind": "unknown", "timestamp": "2023-12-01T00:00:00Z", "changes": [{"key": "/works/OL456W"}]}
        ]
        mock_get.return_value.raise_for_status.return_value = None
        changes, has_more = fetch_recent_changes("2023-12-01", "add-book")
        assert len(changes) == 1
        assert changes[0]["kind"] == "add-book"
        assert has_more is False

def test_fetch_recent_changes_empty():
    with patch("requests.get") as mock_get:
        mock_get.return_value.json.return_value = []
        mock_get.return_value.raise_for_status.return_value = None
        changes, has_more = fetch_recent_changes("2023-12-01", "add-book")
        assert len(changes) == 0
        assert has_more is False

def test_fetch_recent_changes_error():
    with patch("requests.get") as mock_get:
        mock_get.side_effect = requests.RequestException("API error")
        changes, has_more = fetch_recent_changes("2023-12-01", "add-book")
        assert len(changes) == 0
        assert has_more is False
        with open("error.log", "r") as f:
            assert "Error fetching" in f.read()

def test_ingest_data():
    with patch("src.ingest.fetch_recent_changes") as mock_fetch:
        mock_fetch.return_value = (
            [{"kind": "add-book", "timestamp": "2023-12-01T00:00:00Z", "changes": [{"key": "/books/OL123M"}]}],
            False
        )
        count = ingest_data()
        assert count > 0
        with open("recent_changes.json", "r") as f:
            data = json.load(f)
            assert len(data) == count
