import psycopg2
from src.ingest import ingest_data
from src.load import load_data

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
        recent_count_ingest, authors_count_ingest = ingest_data()
        print(f"Ingestion complete. Processed {recent_count_ingest} Recent Changes and {authors_count_ingest} Authors.")
        print("Starting loading...")
        recent_count_load, authors_count_load = load_data()
        print(f"Loading complete. Loaded {recent_count_load} Recent Changes and {authors_count_load} Authors into database.")
    except Exception as e:
        print(f"Application failed: {e}")
        raise