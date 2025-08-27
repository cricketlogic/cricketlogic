# CricketLogic - DuckDB-based Cricket Data Warehouse

CricketLogic is a Python library for ingesting and analyzing cricket match data from YAML files (Cricsheet format) using DuckDB as the data warehouse backend.

## Features

- Efficient ingestion of Cricsheet YAML files into DuckDB
- Powerful querying capabilities for cricket data analysis
- Predefined analytical views for common cricket metrics
- Natural language query interface using DSPy agents
- Natural language view creation interface using DSPy agents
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

# Query data with SQL
cricketlogic query "SELECT * FROM matches LIMIT 10"

# Ask natural language questions
cricketlogic ask "Who are the top batsmen by runs scored?"

# List all available views
cricketlogic views list

# List predefined views with descriptions
cricketlogic views predefined

# Create a custom view with SQL
cricketlogic views create my_view "SELECT * FROM matches WHERE match_type = 'Test'"

# Create a view from natural language description
cricketlogic views create-nl "Show me batsmen with strike rate above 150"

# Show view definition
cricketlogic views show batting_performance

# Start web service
cricketlogic serve --host 0.0.0.0 --port 8000
```

### Python API

```python
from cricketlogic import CricketDB

db = CricketDB()
db.ingest_directory('/path/to/yaml/files')

# Query data with SQL
results = db.query("SELECT * FROM matches LIMIT 10")

# List views
views = db.list_views()

# Create custom view
db.create_custom_view("my_view", "SELECT * FROM matches WHERE match_type = 'Test'")

# Get view definition
definition = db.get_view_definition("batting_performance")

# Close database connection
db.close()
```

## Data Model

The library creates the following tables in DuckDB:
- matches: Basic match information
- innings: Innings data for each match
- deliveries: Ball-by-ball delivery data
- players: Player information
- teams: Team information

## Predefined Analytical Views

CricketLogic comes with several predefined analytical views for common cricket metrics:

1. **batting_performance**: Comprehensive batting statistics including runs, average, strike rate, fours, sixes, etc.
2. **bowling_performance**: Detailed bowling statistics including wickets, economy, average, strike rate, etc.
3. **partnerships**: Partnership data between batsmen
4. **match_summary**: Summary information for each match
5. **fantasy_points**: Fantasy cricket points calculation for players

Example queries using these views:

```sql
-- Top batsmen by strike rate (min 20 balls faced)
SELECT batsman, team, strike_rate 
FROM batting_performance 
WHERE balls_faced >= 20 
ORDER BY strike_rate DESC 
LIMIT 10;

-- Best economy bowlers (min 100 balls bowled)
SELECT bowler, team, economy_rate 
FROM bowling_performance 
WHERE balls_bowled >= 100 
ORDER BY economy_rate ASC 
LIMIT 10;

-- Fantasy points for players in a specific match type
SELECT player, team, total_fantasy_points 
FROM fantasy_points 
WHERE match_type = 'ODI' 
ORDER BY total_fantasy_points DESC 
LIMIT 20;
```

## Natural Language Agents

CricketLogic includes two DSPy-powered agents for natural language interaction:

1. **Query Agent**: Answers natural language questions about cricket data
2. **View Creation Agent**: Creates new views from natural language descriptions

### Query Agent

The query agent can answer questions like:
- "Who are the top batsmen by runs scored?"
- "Which bowlers have the best economy rates?"
- "Show me matches played in London"

### View Creation Agent

The view creation agent can create views from descriptions like:
- "Create a view of batsmen with strike rate above 150"
- "Show me bowlers with economy rate under 5.0"

## Web API Endpoints

Once the web service is running, you can access the following endpoints:

- `GET /health` - Health check
- `GET /tables` - List all tables
- `GET /schema/{table_name}` - Get schema for a specific table
- `GET /views` - List all views
- `GET /views/predefined` - List predefined views with descriptions
- `POST /views` - Create a custom view
- `POST /views/natural-language` - Create a view from natural language description
- `GET /views/{view_name}` - Get the definition of a view
- `POST /query` - Execute a SQL query
- `POST /ask` - Ask a natural language question

## License

MIT