# CricketLogic Usage Example

This example demonstrates how to use CricketLogic to ingest and analyze cricket match data.

## Installation

```bash
pip install cricketlogic
```

## Python API Usage

```python
from cricketlogic import CricketDB

# Initialize the database
db = CricketDB("my_cricket_data.duckdb")

# Ingest data from a directory of YAML files
db.ingest_directory("/path/to/cricsheet/yaml/files")

# Query the data
results = db.query("SELECT * FROM matches LIMIT 5")
for row in results:
    print(row)

# Close the database connection
db.close()
```

## CLI Usage

```bash
# Ingest data from YAML files
cricketlogic ingest /path/to/cricsheet/yaml/files --db-path my_cricket_data.duckdb

# Query data
cricketlogic query "SELECT * FROM matches LIMIT 5" --db-path my_cricket_data.duckdb

# Start web service
cricketlogic serve --host 0.0.0.0 --port 8000 --db-path my_cricket_data.duckdb
```

## Web API Usage

Once the web service is running, you can query the database using HTTP requests:

```bash
# Get list of tables
curl http://localhost:8000/tables

# Execute a query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT * FROM matches LIMIT 5"}'
```

## Data Model

The library creates the following tables in DuckDB:

1. `matches` - Basic match information
2. `innings` - Innings data for each match
3. `deliveries` - Ball-by-ball delivery data
4. `players` - Player information
5. `teams` - Team information
```