import psycopg2
from src.ingest import ingest_data


def connect_to_db():
    """Verify database connection."""
    try:
        conn = psycopg2.connect(
            host="db",
            dbname="mydatabase",
            user="user",
            password="password"
        )
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        cur.close()
        conn.close()
        print("DB connection successful.")
    except psycopg2.Error as e:
        print(f"Database connection failed: {e}")
        raise


if __name__ == "__main__":
    print("Data Engineering Take Home Assessment")
    try:
        connect_to_db()
        print("Starting ingestion...")
        count = ingest_data()
        print(f"Ingestion complete. Processed {count} records.")
    except Exception as e:
        print(f"Application failed: {e}")
        raise
