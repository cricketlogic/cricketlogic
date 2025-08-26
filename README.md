# CricketLogic - DuckDB-based Cricket Data Warehouse

CricketLogic is a Python library for ingesting and analyzing cricket match data from YAML files (Cricsheet format) using DuckDB as the data warehouse backend.

## Features

- Efficient ingestion of Cricsheet YAML files into DuckDB
- Powerful querying capabilities for cricket data analysis
- CLI interface for data management
- Web service API for programmatic access
- Schema-optimized for cricket analytics

## Installation

```bash
pip install cricketlogic
```

## Usage

### CLI

```bash
# Ingest data from YAML files
cricketlogic ingest /path/to/yaml/files

# Query data
cricketlogic query "SELECT * FROM matches LIMIT 10"

# Start web service
cricketlogic serve --host 0.0.0.0 --port 8000
```

### Python API

```python
from cricketlogic import CricketDB

db = CricketDB()
db.ingest_directory('/path/to/yaml/files')
results = db.query("SELECT * FROM matches LIMIT 10")
```

## Data Model

The library creates the following tables in DuckDB:
- matches: Basic match information
- innings: Innings data for each match
- deliveries: Ball-by-ball delivery data
- players: Player information
- teams: Team information

## License

MIT