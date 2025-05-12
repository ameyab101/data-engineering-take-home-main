import requests
import json

# API configurations
API_BASE_URL = "https://openlibrary.org"
DATE_RANGE = ["2023-12-01", "2023-12-02", "2023-12-03"]
KINDS = {"add-cover", "add-book", "edit-book", "merge-authors"}


def fetch_recent_changes(date, kind, limit=1000, offset=0):
    """Fetch Recent Changes for a date and kind using pagination."""
    # Convert YYYY-MM-DD to YYYY/MM/DD
    year, month, day = date.split("-")
    url = f"{API_BASE_URL}/recentchanges/{year}/{month}/{day}/{kind}.json?limit={limit}&offset={offset}"
    print(f"Fetching URL: {url}")
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        print(f"Received {len(data)} records from {url}")
        filtered_data = [entry for entry in data if entry["kind"] in KINDS]
        print(f"Filtered to {len(filtered_data)} records for kinds {KINDS}")
        has_more = len(data) == limit
        print(f"Has more: {has_more}")
        return filtered_data, has_more
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        with open("error.log", "a") as f:
            f.write(f"Error fetching {url}: {e}\n")
        return [], False


def ingest_data():
    """Ingest recent changes data for given dates and kinds."""
    all_changes = []
    for date in DATE_RANGE:
        for kind in KINDS:
            offset = 0
            while True:
                changes, has_more = fetch_recent_changes(date, kind, limit=1000, offset=offset)
                all_changes.extend(changes)
                print(f"Total records so far: {len(all_changes)}")
                if not has_more:
                    break
                offset += 1000
    with open("recent_changes.json", "w") as f:
        json.dump(all_changes, f)
    return len(all_changes)


if __name__ == "__main__":
    record_count = ingest_data()
    print(f"Ingested {record_count} recent changes records.")
