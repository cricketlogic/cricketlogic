# Python API Reference

Complete Python API reference for CricketLogic.

## CricketDB

The main class for interacting with the cricket data warehouse.

### Constructor

```python
from cricketlogic import CricketDB

db = CricketDB(db_path: str = "cricket.duckdb")
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `db_path` | `str` | `"cricket.duckdb"` | Path to the DuckDB database file |

**Example:**

```python
# Default database
db = CricketDB()

# Custom path
db = CricketDB("/data/cricket.duckdb")
```

### Methods

#### query

Execute a SQL query against the database.

```python
db.query(sql: str) -> List[tuple]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `sql` | `str` | SQL query to execute |

**Returns:** List of tuples containing query results.

**Example:**

```python
results = db.query("SELECT * FROM matches LIMIT 10")
for row in results:
    print(row)
```

---

#### ingest_directory

Ingest all YAML/YML files recursively in a directory.

```python
db.ingest_directory(directory_path: str) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `directory_path` | `str` | Path to directory containing YAML files |

**Example:**

```python
db.ingest_directory("/path/to/yaml/files")
```

---

#### ingest_match

Ingest a single match into the database.

```python
db.ingest_match(data: dict, match_id: str) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `data` | `dict` | Parsed YAML match data |
| `match_id` | `str` | Unique identifier for the match |

**Example:**

```python
import yaml

with open("match.yaml") as f:
    data = yaml.safe_load(f)

db.ingest_match(data, "match_123")
```

---

#### match_exists

Check if a match already exists in the database.

```python
db.match_exists(match_id: str) -> bool
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `match_id` | `str` | Match identifier to check |

**Returns:** `True` if match exists, `False` otherwise.

---

#### list_views

List all views in the database.

```python
db.list_views() -> List[str]
```

**Returns:** List of view names.

**Example:**

```python
views = db.list_views()
print(views)
# ['batting_performance', 'bowling_performance', 'partnerships', ...]
```

---

#### create_custom_view

Create a custom view in the database.

```python
db.create_custom_view(view_name: str, sql_query: str) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `view_name` | `str` | Name for the new view |
| `sql_query` | `str` | SQL query defining the view |

**Example:**

```python
db.create_custom_view(
    "high_scorers",
    "SELECT * FROM batting_performance WHERE runs_scored > 100"
)
```

---

#### get_view_definition

Get the SQL definition of a view.

```python
db.get_view_definition(view_name: str) -> str
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `view_name` | `str` | Name of the view |

**Returns:** SQL definition string, or empty string if not found.

---

#### get_tables

Return a list of all table names.

```python
db.get_tables() -> List[str]
```

**Returns:** List of table names.

**Example:**

```python
tables = db.get_tables()
# ['matches', 'innings', 'deliveries', 'players', 'teams', ...]
```

---

#### describe_table

Describe a table's schema.

```python
db.describe_table(table_name: str) -> List[Dict[str, Any]]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `table_name` | `str` | Name of the table |

**Returns:** List of column definitions with keys: `name`, `type`, `null`, `key`, `default`, `extra`.

**Example:**

```python
schema = db.describe_table("matches")
for col in schema:
    print(f"{col['name']}: {col['type']}")
```

---

#### get_warehouse_info

Get detailed information about the data warehouse.

```python
db.get_warehouse_info() -> str
```

**Returns:** Formatted string with schema information for agents.

---

#### get_warehouse_schema

Get the schema of the data warehouse as a dictionary.

```python
db.get_warehouse_schema() -> Dict[str, List[str]]
```

**Returns:** Dictionary mapping table names to column lists, plus a `"views"` key.

---

#### ingest_player_registry

Ingest player registry data from CSV files.

```python
db.ingest_player_registry(
    people_csv_path: str,
    names_csv_path: str
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `people_csv_path` | `str` | Path to people.csv file |
| `names_csv_path` | `str` | Path to names.csv file |

---

#### parse_yaml_file

Parse a Cricsheet YAML file.

```python
db.parse_yaml_file(file_path: str) -> dict
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `file_path` | `str` | Path to YAML file |

**Returns:** Parsed YAML data as dictionary.

---

#### close

Close the database connection.

```python
db.close() -> None
```

**Example:**

```python
db = CricketDB()
try:
    results = db.query("SELECT * FROM matches")
finally:
    db.close()
```

---

## Complete Example

```python
from cricketlogic import CricketDB

# Initialize database
db = CricketDB("cricket.duckdb")

try:
    # Get database info
    tables = db.get_tables()
    print(f"Tables: {tables}")

    views = db.list_views()
    print(f"Views: {views}")

    # Query batting statistics
    results = db.query("""
        SELECT batsman, SUM(runs_scored) as total_runs
        FROM batting_performance
        WHERE match_type = 'ODI'
        GROUP BY batsman
        ORDER BY total_runs DESC
        LIMIT 10
    """)

    print("\nTop ODI Batsmen:")
    for row in results:
        print(f"  {row[0]}: {row[1]} runs")

    # Create a custom view
    db.create_custom_view(
        "century_makers",
        """
        SELECT batsman, team, runs_scored, match_type
        FROM batting_performance
        WHERE runs_scored >= 100
        """
    )

    # Query the custom view
    centuries = db.query("SELECT * FROM century_makers LIMIT 5")
    print("\nRecent Centuries:")
    for row in centuries:
        print(f"  {row}")

finally:
    db.close()
```

## Agents

### CricketQueryModule

Natural language query agent.

```python
from cricketlogic.agents import CricketQueryModule

query_module = CricketQueryModule(db_path: str = "cricket.duckdb")
result = query_module.forward(question: str)
```

**Result attributes:**

- `answer` - Natural language answer
- `sql_query` - Generated SQL query

### ViewCreationModule

Natural language view creation agent.

```python
from cricketlogic.agents import ViewCreationModule

view_module = ViewCreationModule(db_path: str = "cricket.duckdb")
result = view_module.forward(description: str)
```

**Result attributes:**

- `view_name` - Generated view name
- `sql_query` - Generated SQL query
- `validation` - Validation result
- `message` - Status message

## See Also

- [CLI Reference](cli.md)
- [REST API Reference](rest-api.md)
- [Data Model](data-model.md)
