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

# Query the data with SQL
results = db.query("SELECT * FROM matches LIMIT 5")
for row in results:
    print(row)

# Get warehouse information for agents
info = db.get_warehouse_info()
print("Warehouse Info:", info)

# List available views
views = db.list_views()
print("Available views:", views)

# Query a predefined view with filtering
batting_stats = db.query("SELECT * FROM batting_performance WHERE match_type = 'ODI' AND balls_faced > 10 ORDER BY strike_rate DESC LIMIT 5")
for row in batting_stats:
    print(row)

# Create a custom view with filtering
db.create_custom_view("recent_odi_matches", "SELECT * FROM matches WHERE match_type = 'ODI' AND dates[1] > '2023-01-01'")

# Get view definition
definition = db.get_view_definition("batting_performance")
print("View definition:", definition)

# Close the database connection
db.close()
```

## CLI Usage

```bash
# Ingest data from YAML files
cricketlogic ingest /path/to/cricsheet/yaml/files --db-path my_cricket_data.duckdb

# Query data with SQL
cricketlogic query "SELECT * FROM matches LIMIT 5" --db-path my_cricket_data.duckdb

# Get information about the data warehouse
cricketlogic info --db-path my_cricket_data.duckdb

# Ask natural language questions
cricketlogic ask "Who are the top batsmen by runs scored in ODI matches?" --db-path my_cricket_data.duckdb

# List all available views
cricketlogic views list --db-path my_cricket_data.duckdb

# List predefined views with descriptions
cricketlogic views predefined --db-path my_cricket_data.duckdb

# Create a custom view with SQL
cricketlogic views create top_batsmen "SELECT * FROM batting_performance WHERE strike_rate > 150 AND match_type = 'T20'" --db-path my_cricket_data.duckdb

# Create a view from natural language description
cricketlogic views create-nl "Show me bowlers with economy rate under 5.0 in Test matches" --db-path my_cricket_data.duckdb

# Show view definition
cricketlogic views show batting_performance --db-path my_cricket_data.duckdb

# Start web service
cricketlogic serve --host 0.0.0.0 --port 8000 --db-path my_cricket_data.duckdb
```

## Web API Usage

Once the web service is running, you can query the database using HTTP requests:

```bash
# Get list of tables
curl http://localhost:8000/tables

# Get warehouse information
curl http://localhost:8000/info

# Get list of views
curl http://localhost:8000/views

# Get predefined views with descriptions
curl http://localhost:8000/views/predefined

# Get view definition
curl http://localhost:8000/views/batting_performance

# Create a custom view
curl -X POST http://localhost:8000/views \
  -H "Content-Type: application/json" \
  -d '{"name": "recent_matches", "sql": "SELECT * FROM matches WHERE dates[1] > \"2023-01-01\" AND match_type = \"ODI\""}'

# Create a view from natural language description
curl -X POST http://localhost:8000/views/natural-language \
  -H "Content-Type: application/json" \
  -d '{"description": "Show me batsmen with strike rate above 150 in T20 matches"}'

# Execute a SQL query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT * FROM batting_performance WHERE match_type = \"ODI\" ORDER BY strike_rate DESC LIMIT 5"}'

# Ask a natural language question
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Who are the top batsmen by runs scored in ICC World Cup matches?"}'
```

## Natural Language Agents

CricketLogic includes two DSPy-powered agents for natural language interaction:

1. **Query Agent**: Answers natural language questions about cricket data
2. **View Creation Agent**: Creates new views from natural language descriptions

Example natural language queries:
- "Who are the top batsmen by runs scored in ODI matches?"
- "Which bowlers have the best economy rates in Test matches?"
- "Show me matches played in London during The Ashes"

Example natural language view descriptions:
- "Create a view of batsmen with strike rate above 150 in T20 matches"
- "Show me bowlers with economy rate under 5.0 in male cricket"

## Predefined Analytical Views

CricketLogic comes with several predefined analytical views for common cricket metrics:

1. **batting_performance**: Comprehensive batting statistics including runs, average, strike rate, fours, sixes, etc.
2. **bowling_performance**: Detailed bowling statistics including wickets, economy, average, strike rate, etc.
3. **partnerships**: Partnership data between batsmen
4. **match_summary**: Summary information for each match
5. **fantasy_points**: Fantasy cricket points calculation for players

Example queries using these views with filtering:

```sql
-- Top batsmen by strike rate in ODI matches (min 20 balls faced)
SELECT batsman, team, strike_rate 
FROM batting_performance 
WHERE balls_faced >= 20 AND match_type = 'ODI'
ORDER BY strike_rate DESC 
LIMIT 10;

-- Best economy bowlers in Test matches (min 100 balls bowled)
SELECT bowler, team, economy_rate 
FROM bowling_performance 
WHERE balls_bowled >= 100 AND match_type = 'Test'
ORDER BY economy_rate ASC 
LIMIT 10;

-- Fantasy points for players in ICC World Cup matches
SELECT player, team, total_fantasy_points 
FROM fantasy_points 
WHERE competition = 'ICC World Cup'
ORDER BY total_fantasy_points DESC 
LIMIT 20;
```

## Important Features

### Duplicate Detection
Matches are uniquely identified by their filename. When ingesting data, the system automatically checks if a match with the same filename has already been ingested and skips duplicates.

### Filtering Criteria
For nearly all aggregate queries, you should consider filtering by these important criteria:
- **match_type**: 'Test', 'ODI', 'T20', etc.
- **competition**: 'ICC World Cup', 'The Ashes', etc.
- **gender**: 'male', 'female'

These filters are automatically considered in the predefined views and should be used in custom queries for meaningful results.

## Data Model

The library creates the following tables in DuckDB:

1. `matches` - Basic match information
2. `innings` - Innings data for each match
3. `deliveries` - Ball-by-ball delivery data
4. `players` - Player information
5. `teams` - Team information
```
```
```