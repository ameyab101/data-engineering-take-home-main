# Data Engineering Take Home Assignment: Open Library Data Pipeline

## Overview
This project implements a data pipeline to ingest and load Open Library data for analytics. It fetches Recent Changes (e.g., book additions, cover updates) and Authors data from the Open Library API, stores it in JSON files, and loads it into a PostgreSQL database. The pipeline processes ~12,086 Recent Changes and ~1,029 Authors.

## Key features:

Ingestion: Fetches data for 2023-12-01 to 2023-12-03 across multiple change types (e.g., add-book, add-cover).

Temporary Storage: Saves data as recent_changes.json and authors.json.

Loading: Populates a Dockerized PostgreSQL database with a schema tailored to the API’s response structure.

Testing: Includes unit tests for ingestion and loading steps.

## Process and Design Decisions
The pipeline consists of two main steps: Ingestion and Loading.
Ingestion

Source: Open Library API (https://openlibrary.org/recentchanges/YYYY/MM/DD/kind.json and /authors/OL...A.json).

Process:
>Fetches Recent Changes for specified dates and kinds (add-cover, add-book, edit-book, merge-authors).

>Extracts unique author keys (e.g., /authors/OL123A) from changes.

>Fetches author data in parallel using 3 threads to avoid rate limits (429 errors).

>Saves data to recent_changes.json (12,086 records) and authors.json (1,029 records).


## Design Choices:
Parallel processing with ThreadPoolExecutor (3 workers) balances speed and avoids API errors.

Exponential backoff (1s, 2s, 4s) handles rate limits (if hit).

Logs errors to error.log


## Loading

### Destination: Dockerized PostgreSQL database (postgres:15).
Schema:

recent_changes:```CREATE TABLE recent_changes (
    id SERIAL PRIMARY KEY,
    api_id VARCHAR(50),
    kind VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    comment TEXT,
    changes JSONB NOT NULL,
    author JSONB,
    ip VARCHAR(50),
    data JSONB
);```


authors:```CREATE TABLE authors (
    key VARCHAR(50) PRIMARY KEY,
    name VARCHAR(255),
    latest_revision INTEGER,
    revision INTEGER,
    created TIMESTAMP WITH TIME ZONE,
    last_modified TIMESTAMP WITH TIME ZONE,
    type JSONB,
    data JSONB NOT NULL
);```



### Process:
Reads recent_changes.json and authors.json.

Loads data into PostgreSQL using psycopg2, handling missing fields (e.g., name, api_id).

12,086 changes and 1,029 authors data processed.


### Design Choices:
JSONB for nested fields (e.g., changes, author, type) ensures flexibility and simplifies schema design for unstructured or evolving response.

Nullable fields to handle missing data.

SERIAL primary key for missing id.

ON CONFLICT DO NOTHING for authors to prevents duplicate key errors.


## Testing

Unit Tests: tests/test_ingest.py and tests/test_load.py cover ingestion (API fetching, error handling) and loading (table creation, data insertion).

Coverage: 9 tests validate pagination, missing fields, and database operations.

Execution: Run with pytest in Docker.

## Prerequisites

Docker: Required to run the PostgreSQL database and Python application.

Docker Compose: For orchestrating services.

Hardware: 16GB RAM, 8 CPU cores recommended.


## Setup and Running the Code


### Unzip and Ensure Files:

app.py: Main application.

src/ingest.py: Ingestion logic.

src/load.py: Loading logic.

tests/: Unit tests.

Dockerfile: Python app container.

docker-compose.yml: Defines services (Python app, PostgreSQL).

requirements.txt: Lists dependencies (requests, psycopg2, pytest).
.git


## Build and Run:

Clear previous state (optional)

```docker-compose down -v```

### Build & Run

```docker-compose up --build```

## Output:

### Artifacts:
recent_changes.json: ~12,086 records.

authors.json: ~1,029 records.

error.log: API or loading errors (if any).

PostgreSQL database with populated tables.


## Verify Data:

### Access PostgreSQL

```docker exec -it $(docker compose ps -q db) psql -U user -d mydatabase```

### Query tables
>SELECT count(*) FROM recent_changes;  ~12086

>SELECT id, kind, timestamp, changes->0->'key' FROM recent_changes LIMIT 2;

>SELECT count(*) FROM authors;  ~1029

>SELECT key, name, created, last_modified FROM authors WHERE key = '/authors/OL7349818A';

## Run Unit Tests:

```docker-compose up -d```

```docker exec -it $(docker compose ps -q pythonapp) pytest tests/ -v```


## Check Logs:
```docker logs $(docker compose ps -q pythonapp) > pipeline.log```

```cat pipeline.log```

```cat error.log```  # If not empty
