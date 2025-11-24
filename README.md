# CricketLogic - DuckDB-based Cricket Data Warehouse

CricketLogic is a Python library for ingesting and analyzing cricket match data from YAML files (Cricsheet format) using DuckDB as the data warehouse backend.

## Features

- Efficient ingestion of Cricsheet YAML files into DuckDB
- Powerful querying capabilities for cricket data analysis
- Predefined analytical views for common cricket metrics
- Natural language query interface using DSPy agents
- Natural language view creation interface using DSPy agents
- Automatic duplicate detection (matches are identified by filename)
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
cricketlogic ask "Who are the top batsmen by runs scored in ODI matches?"

# Get information about the data warehouse schema
cricketlogic info

# List all available views
cricketlogic views list

# List predefined views with descriptions
cricketlogic views predefined

# Create a custom view with SQL
cricketlogic views create my_view "SELECT * FROM matches WHERE match_type = 'Test'"

# Create a view from natural language description
cricketlogic views create-nl "Show me batsmen with strike rate above 150 in T20 matches"

# Show view definition
cricketlogic views show batting_performance

# Start web service
export CRICKETLOGIC_API_TOKEN="super-secret-token"
cricketlogic serve --host 0.0.0.0 --port 8000 --api-token "$CRICKETLOGIC_API_TOKEN"
```

### Authentication

CricketLogic supports two authentication modes for the API (all endpoints except `/health`):

1. **Static Bearer token** – provide `--api-token` (or set `CRICKETLOGIC_API_TOKEN`) when running `cricketlogic serve`, then send `Authorization: Bearer <token>` from your client. The UI can read this value via `VITE_API_TOKEN`.
2. **Google Sign-In** – provide `--google-client-id` (or set `GOOGLE_CLIENT_ID`) with your OAuth client ID. The backend validates Google ID tokens and the UI can render a “Sign in with Google” button when `VITE_GOOGLE_CLIENT_ID` is defined. Once signed in, requests automatically attach the Google ID token.

You may set both options simultaneously; Google tokens are preferred when present.

### Python API

```python
from cricketlogic import CricketDB

db = CricketDB()
db.ingest_directory('/path/to/yaml/files')

# Query data with SQL
results = db.query("SELECT * FROM matches LIMIT 10")

# Get warehouse information for agents
info = db.get_warehouse_info()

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

## Natural Language Agents

CricketLogic includes two DSPy-powered agents for natural language interaction:

1. **Query Agent**: Answers natural language questions about cricket data
2. **View Creation Agent**: Creates new views from natural language descriptions

### Query Agent

The query agent can answer questions like:
- "Who are the top batsmen by runs scored in ODI matches?"
- "Which bowlers have the best economy rates in Test matches?"
- "Show me matches played in London during The Ashes"

### View Creation Agent

The view creation agent can create views from descriptions like:
- "Create a view of batsmen with strike rate above 150 in T20 matches"
- "Show me bowlers with economy rate under 5.0 in male cricket"

## Web API Endpoints

Once the web service is running, you can access the following endpoints:

- `GET /health` - Health check
- `GET /tables` - List all tables
- `GET /schema/{table_name}` - Get schema for a specific table
- `GET /info` - Get information about the data warehouse schema
- `GET /views` - List all views
- `GET /views/predefined` - List predefined views with descriptions
- `POST /views` - Create a custom view
- `POST /views/natural-language` - Create a view from natural language description
- `GET /views/{view_name}` - Get the definition of a view
- `POST /query` - Execute a SQL query
- `POST /ask` - Ask a natural language question

## Important Features

### Duplicate Detection
Matches are uniquely identified by their filename. When ingesting data, the system automatically checks if a match with the same filename has already been ingested and skips duplicates.

### Filtering Criteria
For nearly all aggregate queries, you should consider filtering by these important criteria:
- **match_type**: 'Test', 'ODI', 'T20', etc.
- **competition**: 'ICC World Cup', 'The Ashes', etc.
- **gender**: 'male', 'female'

These filters are automatically considered in the predefined views and should be used in custom queries for meaningful results.

## License

MIT
