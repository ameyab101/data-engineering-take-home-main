import pytest
import requests
import json
from unittest.mock import patch
from src.ingest import fetch_recent_changes, fetch_author_data, ingest_data

def test_fetch_recent_changes_valid():
    with patch("requests.get") as mock_get:
        # Mock 1000 records
        mock_data = [
            {"kind": "add-book", "timestamp": "2023-12-01T00:00:00Z", "changes": [{"key": "/authors/OL123A"}]}
        ] + [
            {"kind": "edit-book", "timestamp": "2023-12-01T00:00:00Z", "changes": [{"key": f"/works/OL{i}W"}]}
            for i in range(999)  # make 1000 total
        ]
        mock_get.return_value.json.return_value = mock_data
        mock_get.return_value.raise_for_status.return_value = None
        changes, has_more = fetch_recent_changes("2023-12-01", "add-book", limit=1000)
        assert len(changes) == 1
        assert changes[0]["kind"] == "add-book"
        assert has_more is True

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

def test_fetch_author_data_valid():
    with patch("requests.get") as mock_get:
        mock_get.return_value.json.return_value = {
            "key": "/authors/OL123A",
            "name": "Mike Author"
        }
        mock_get.return_value.raise_for_status.return_value = None
        author_data = fetch_author_data(("/authors/OL123A", 1))
        assert author_data["key"] == "/authors/OL123A"
        assert author_data["name"] == "Mike Author"

def test_fetch_author_data_error():
    with patch("requests.get") as mock_get:
        mock_get.side_effect = requests.RequestException("API error")
        author_data = fetch_author_data(("/authors/OL123A", 1))
        assert author_data is None
        with open("error.log", "r") as f:
            assert "Error fetching author" in f.read()

def test_ingest_data():
    with patch("src.ingest.fetch_recent_changes") as mock_fetch_changes, \
         patch("src.ingest.fetch_author_data") as mock_fetch_author:
        mock_fetch_changes.return_value = (
            [{"kind": "add-book", "timestamp": "2023-12-01T00:00:00Z", "changes": [{"key": "/authors/OL123A"}]}],
            False
        )
        mock_fetch_author.return_value = {
            "key": "/authors/OL123A",
            "name": "Mike Author"
        }
        recent_count, authors_count = ingest_data()
        assert recent_count > 0
        assert authors_count > 0
        with open("recent_changes.json", "r") as f:
            recent_data = json.load(f)
            assert len(recent_data) == recent_count
        with open("authors.json", "r") as f:
            authors_data = json.load(f)
            assert len(authors_data) == authors_count