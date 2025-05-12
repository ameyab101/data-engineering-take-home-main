import pytest
import psycopg2
import json
from unittest.mock import patch, mock_open
from src.load import create_tables, load_recent_changes, load_authors

@pytest.fixture
def conn():
    conn = psycopg2.connect(
        host="db",
        dbname="mydatabase",
        user="user",
        password="password"
    )
    yield conn
    conn.rollback()
    conn.close()

def test_create_tables(conn):
    create_tables(conn)
    with conn.cursor() as cur:
        cur.execute("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'recent_changes');")
        assert cur.fetchone()[0]
        cur.execute("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'authors');")
        assert cur.fetchone()[0]

def test_load_recent_changes(conn):
    mock_data = [{
        "kind": "add-cover",
        "timestamp": "2024-01-01T23:55:32.412880",
        "changes": [{"key": "/books/OL13423223M", "revision": 3}]
    }]
    with patch("builtins.open", mock_open(read_data=json.dumps(mock_data))):
        count = load_recent_changes(conn, "recent_changes.json")
    assert count == 1
    with conn.cursor() as cur:
        cur.execute("SELECT id, api_id, kind, timestamp, comment, changes, author, ip, data FROM recent_changes;")
        result = cur.fetchone()
        assert result[0] >= 1  # SERIAL id
        assert result[1] is None  # api_id missing
        assert result[2] == "add-cover"
        assert result[3].isoformat() == "2024-01-01T23:55:32.412880+00:00"
        assert result[4] is None
        assert result[5] == mock_data[0]["changes"]
        assert result[6] is None
        assert result[7] is None
        assert result[8] is None

def test_load_authors(conn):
    mock_data = [{
        "name": "Koen Haegens",
        "key": "/authors/OL13423701A",
        "type": {"key": "/type/author"},
        "latest_revision": 1,
        "revision": 1,
        "created": {"type": "/type/datetime", "value": "2023-12-03T17:41:55.473696"},
        "last_modified": {"type": "/type/datetime", "value": "2023-12-03T17:41:55.473696"}
    }, {
        "key": "/authors/OL7349818A",
        "type": {"key": "/type/author"},
        "latest_revision": 1,
        "revision": 1,
        "created": {"type": "/type/datetime", "value": "2023-12-03T17:42:00.123456"},
        "last_modified": {"type": "/type/datetime", "value": "2023-12-03T17:42:00.123456"}
    }]
    with patch("builtins.open", mock_open(read_data=json.dumps(mock_data))):
        count = load_authors(conn, "authors.json")
    assert count == 2
    with conn.cursor() as cur:
        cur.execute("SELECT key, name, latest_revision, revision, created, last_modified, type, data FROM authors WHERE key = '/authors/OL13423701A';")
        result = cur.fetchone()
        assert result[0] == "/authors/OL13423701A"
        assert result[1] == "Koen Haegens"
        assert result[2] == 1
        assert result[3] == 1
        assert result[4].isoformat() == "2023-12-03T17:41:55.473696+00:00"
        assert result[5].isoformat() == "2023-12-03T17:41:55.473696+00:00"
        assert result[6] == mock_data[0]["type"]
        assert result[7] == mock_data[0]
        cur.execute("SELECT key, name, latest_revision, revision, created, last_modified, type, data FROM authors WHERE key = '/authors/OL7349818A';")
        result = cur.fetchone()
        assert result[0] == "/authors/OL7349818A"
        assert result[1] is None
        assert result[2] == 1
        assert result[3] == 1
        assert result[4].isoformat() == "2023-12-03T17:42:00.123456+00:00"
        assert result[5].isoformat() == "2023-12-03T17:42:00.123456+00:00"
        assert result[6] == mock_data[1]["type"]
        assert result[7] == mock_data[1]