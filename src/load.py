import psycopg2
import json
from psycopg2.extras import Json


def create_tables(conn):
    """Create recent_changes and authors tables."""
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS recent_changes (
                    id SERIAL PRIMARY KEY,
                    api_id VARCHAR(50),
                    kind VARCHAR(50) NOT NULL,
                    timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
                    comment TEXT,
                    changes JSONB NOT NULL,
                    author JSONB,
                    ip VARCHAR(50),
                    data JSONB
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS authors (
                    key VARCHAR(50) PRIMARY KEY,
                    name VARCHAR(255),
                    latest_revision INTEGER,
                    revision INTEGER,
                    created TIMESTAMP WITH TIME ZONE,
                    last_modified TIMESTAMP WITH TIME ZONE,
                    type JSONB,
                    data JSONB NOT NULL
                );
            """)
        conn.commit()
        print("Created tables recent_changes and authors.")
    except psycopg2.Error as e:
        print(f"Error creating tables: {e}")
        conn.rollback()
        raise


def load_recent_changes(conn, filepath="recent_changes.json"):
    """Load recent_changes.json into recent_changes table."""
    try:
        with open(filepath, "r") as f:
            data = json.load(f)

        with conn.cursor() as cur:
            for record in data:
                cur.execute("""
                    INSERT INTO recent_changes (api_id, kind, timestamp, comment, changes, author, ip, data)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                """, (
                    record.get("id"),
                    record["kind"],
                    record["timestamp"],
                    record.get("comment"),
                    Json(record["changes"]),
                    Json(record.get("author")),
                    record.get("ip"),
                    Json(record.get("data"))
                ))

        conn.commit()
        print(f"Loaded {len(data)} records into recent_changes table.")
        return len(data)
    except (psycopg2.Error, json.JSONDecodeError, KeyError) as e:
        print(f"Error loading recent_changes: {e}")
        conn.rollback()
        raise


def load_authors(conn, filepath="authors.json"):
    """Load authors.json into authors table."""
    try:
        with open(filepath, "r") as f:
            data = json.load(f)

        with conn.cursor() as cur:
            for record in data:
                created = record.get("created", {}).get("value")
                last_modified = record.get("last_modified", {}).get("value")
                cur.execute("""
                    INSERT INTO authors (key, name, latest_revision, revision, created, last_modified, type, data)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (key) DO NOTHING;
                """, (
                    record["key"],
                    record.get("name"),
                    record.get("latest_revision"),
                    record.get("revision"),
                    created,
                    last_modified,
                    Json(record.get("type")),
                    Json(record)
                ))

        conn.commit()
        print(f"Loaded {len(data)} records into authors table.")
        return len(data)
    except (psycopg2.Error, json.JSONDecodeError, KeyError) as e:
        print(f"Error loading authors: {e}")
        conn.rollback()
        raise


def load_data():
    """Load all data into the database."""
    try:
        conn = psycopg2.connect(
            host="db",
            dbname="mydatabase",
            user="user",
            password="password"
        )
        create_tables(conn)
        recent_count = load_recent_changes(conn)
        authors_count = load_authors(conn)
        conn.close()
        return recent_count, authors_count
    except psycopg2.Error as e:
        print(f"Database error: {e}")
        raise