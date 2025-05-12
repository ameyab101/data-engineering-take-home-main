import requests
import json
import time
from concurrent.futures import ThreadPoolExecutor

# API configurations
API_BASE_URL = "https://openlibrary.org"
DATE_RANGE = ["2023-12-01", "2023-12-02", "2023-12-03"]
KINDS = {"add-cover", "add-book", "edit-book", "merge-authors"}

def fetch_recent_changes(date, kind, limit=1000, offset=0):
    """Fetch Recent Changes for a date and kind using pagination."""
    year, month, day = date.split("-")
    url = f"{API_BASE_URL}/recentchanges/{year}/{month}/{day}/{kind}.json?limit={limit}&offset={offset}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        filtered_data = [entry for entry in data if entry["kind"] == kind]
        has_more = len(data) == limit
        return filtered_data, has_more
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        with open("error.log", "a") as f:
            f.write(f"Error fetching {url}: {e}\n")
        return [], False

def fetch_author_data(args):
    """Fetch author data for a given author key (e.g., /authors/OL123A)."""
    author_key, request_number = args
    url = f"{API_BASE_URL}{author_key}.json"
    print(f"Fetching author {request_number}: {url}")
    retries = 3
    for attempt in range(retries):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            time.sleep(1.0)  # Delay to avoid rate limits
            return response.json()
        except requests.exceptions.HTTPError as e:
            if response.status_code == 429:
                if attempt < retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                    print(f"Rate limit exceeded for {url}, retrying in {wait_time}s (attempt {attempt + 1}/{retries})")
                    time.sleep(wait_time)
                    continue
                print(f"Rate limit exceeded for {url} after {retries} attempts: {e}")
            else:
                print(f"Error fetching author {url}: {e}")
            with open("error.log", "a") as f:
                f.write(f"Error fetching author {url}: {e}\n")
            return None
        except Exception as e:
            print(f"Error fetching author {url}: {e}")
            with open("error.log", "a") as f:
                f.write(f"Error fetching author {url}: {e}\n")
            return None
    return None

def ingest_data():
    """Ingest Recent Changes and Authors data for specified dates and kinds."""
    # Step 1: Ingest Recent Changes
    all_changes = []
    for date in DATE_RANGE:
        for kind in KINDS:
            offset = 0
            while True:
                changes, has_more = fetch_recent_changes(date, kind, limit=1000, offset=offset)
                all_changes.extend(changes)
                if not has_more:
                    break
                offset += 1000
    try:
        with open("recent_changes.json", "w") as f:
            json.dump(all_changes, f)
        print(f"Ingested {len(all_changes)} Recent Changes records. Wrote recent_changes.json.")
    except Exception as e:
        print(f"Error writing recent_changes.json: {e}")
        with open("error.log", "a") as f:
            f.write(f"Error writing recent_changes.json: {e}\n")
        raise

    # Step 2: Ingest Authors data for /authors/ keys in changes
    author_keys = set()
    for change in all_changes:
        for change_item in change.get("changes", []):
            key = change_item.get("key", "")
            if key.startswith("/authors/"):
                author_keys.add(key)

    authors = []
    with ThreadPoolExecutor(max_workers=3) as executor:  # Reduced from 5 to 3
        # Create list of (author_key, request_number) tuples
        author_requests = [(key, i) for i, key in enumerate(author_keys, 1)]
        # Map fetch_author_data to author requests in parallel
        results = executor.map(fetch_author_data, author_requests)
        # Collect non-None results
        for author_data in results:
            if author_data:
                authors.append(author_data)
    try:
        with open("authors.json", "w") as f:
            json.dump(authors, f)
        print(f"Ingested {len(authors)} Authors records. Wrote authors.json.")
    except Exception as e:
        print(f"Error writing authors.json: {e}")
        with open("error.log", "a") as f:
            f.write(f"Error writing authors.json: {e}\n")
        raise

    return len(all_changes), len(authors)

if __name__ == "__main__":
    recent_count, authors_count = ingest_data()
    print(f"Completed ingestion: {recent_count} Recent Changes, {authors_count} Authors.")