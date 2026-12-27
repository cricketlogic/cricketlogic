# CricketLogic - DuckDB-based Cricket Data Warehouse

CricketLogic is a Python library for ingesting and analyzing cricket match data from YAML files (Cricsheet format) using DuckDB as the data warehouse backend.

## 🚀 Quick Start (30 seconds)

```bash
# 1. Clone and setup
git clone https://github.com/cricketlogic/cricketlogic.git
cd cricketlogic

# 2. Complete setup + download sample data
make setup-fresh

# 3. Start development servers
make dev

# 4. Open http://localhost:5173 in your browser
```

That's it! The UI will be running with sample data. No authentication needed for exploring data.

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

## Quick Start with Makefile

CricketLogic includes a Makefile for easy development setup:

```bash
# Complete fresh setup (installs everything, downloads sample data)
make setup-fresh

# Start development servers (backend + frontend)
make dev

# Or run individually
make dev-backend   # Backend only (port 8000)
make dev-frontend  # Frontend only (port 5173)
```

### Common Makefile Commands

```bash
# Installation
make install              # Install all dependencies
make install-backend      # Backend only
make install-frontend     # Frontend only

# Development
make dev                  # Run both servers
make info                 # Show environment info

# Data Management
make data-sample          # Download recent matches (7 days)
make data-full            # Download all matches (20k+)
make data-update          # Update with recent matches
make data-registry        # Download player registry

# Code Quality
make test                 # Run tests
make lint                 # Lint code
make format               # Format code

# Help
make help                 # Show all commands
```

## Manual Installation

```bash
# Backend
uv sync

# Frontend
cd cricketlogic-ui && npm install
```

## Usage

### Downloading Data from Cricsheet.org

CricketLogic includes an automatic downloader that fetches matches directly from cricsheet.org:

```bash
# Auto-update with recent matches (recommended for regular updates)
uv run cricketlogic download auto-update --days 7

# Download all available matches (20,000+ matches, ~100MB)
uv run cricketlogic download all

# Download recent matches only
uv run cricketlogic download recent --days 7

# Download by match type
uv run cricketlogic download by-type odi
uv run cricketlogic download by-type t20

# Download by competition
uv run cricketlogic download by-competition ipl
uv run cricketlogic download by-competition bbl

# Download player registry (names, identifiers, external keys)
uv run cricketlogic download registry

# All download commands support --format yaml or --format json
uv run cricketlogic download auto-update --format json --days 30
```

**Recommended workflow:**
1. Initial setup: `uv run cricketlogic download all` (one-time)
2. Download player registry: `uv run cricketlogic download registry` (one-time, then weekly)
3. Regular updates: `uv run cricketlogic download auto-update` (weekly, includes registry by default)

### CLI

```bash
# Ingest data from local YAML files
uv run cricketlogic ingest /path/to/yaml/files

# Query data with SQL
uv run cricketlogic query "SELECT * FROM matches LIMIT 10"

# Ask natural language questions
uv run cricketlogic ask "Who are the top batsmen by runs scored in ODI matches?"

# Get information about the data warehouse schema
uv run cricketlogic info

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

**Authentication is OPTIONAL** - only required for AI Agent features.

Most API endpoints (queries, views, data exploration) work **without authentication**. Authentication is only required for:
- `/ask` - Natural language query agent
- `/views/natural-language` - Natural language view creation

CricketLogic supports two authentication modes:

1. **Static Bearer token** – provide `--api-token` (or set `CRICKETLOGIC_API_TOKEN`) when running `cricketlogic serve`, then send `Authorization: Bearer <token>` from your client. The UI can read this value via `VITE_API_TOKEN`.
2. **Google Sign-In** – provide `--google-client-id` (or set `GOOGLE_CLIENT_ID`) with your OAuth client ID. The backend validates Google ID tokens and the UI can render a "Sign in with Google" button when `VITE_GOOGLE_CLIENT_ID` is defined. Once signed in, requests automatically attach the Google ID token.

You may set both options simultaneously; Google tokens are preferred when present.

**Quick Start (No Auth):**
```bash
# Start server without authentication
uv run cricketlogic serve

# All endpoints work except /ask and /views/natural-language
curl http://localhost:8000/health
curl http://localhost:8000/tables
curl -X POST http://localhost:8000/query -d '{"sql": "SELECT * FROM matches LIMIT 5"}'
```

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

### DSPy Configuration

To enable AI-powered natural language queries, configure DSPy with either Claude or OpenAI:

**Using Claude (Anthropic):**
```bash
export CRICKETLOGIC_DSPY_MODEL="claude-3-5-sonnet-20241022"
export CRICKETLOGIC_DSPY_API_KEY="your-anthropic-api-key"
```

**Using OpenAI:**
```bash
export CRICKETLOGIC_DSPY_MODEL="gpt-4"
export CRICKETLOGIC_DSPY_API_KEY="your-openai-api-key"
```

**Manual provider override:**
```bash
export CRICKETLOGIC_DSPY_PROVIDER="anthropic"  # or "openai"
```

The provider is auto-detected from the model name (models starting with "claude" use Anthropic, "gpt" or "o1" use OpenAI).

**Note:** Without configuration, the agents fall back to simple heuristic pattern matching.

### Query Agent

The query agent can answer questions like:
- "Who are the top batsmen by runs scored in ODI matches?"
- "Which bowlers have the best economy rates in Test matches?"
- "Show me matches played in London during The Ashes"

**CLI Usage:**
```bash
uv run cricketlogic ask "Who are the top batsmen in ODI World Cup?"
```

**API Usage:**
```bash
curl -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{"question": "Who are the top batsmen in ODI World Cup?"}'
```

### View Creation Agent

The view creation agent can create views from descriptions like:
- "Create a view of batsmen with strike rate above 150 in T20 matches"
- "Show me bowlers with economy rate under 5.0 in male cricket"

**CLI Usage:**
```bash
uv run cricketlogic views create-nl "Batsmen with strike rate above 150 in ODI"
```

**API Usage:**
```bash
curl -X POST http://localhost:8000/views/natural-language \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{"description": "Batsmen with strike rate above 150 in ODI"}'
```

## Web API Endpoints

Once the web service is running, you can access the following endpoints:

### Data Management (No Auth Required)
- `GET /health` - Health check
- `POST /download/auto-update` - Auto-update database with recent matches from cricsheet.org

### Schema & Metadata (No Auth Required)
- `GET /tables` - List all tables
- `GET /schema/{table_name}` - Get schema for a specific table
- `GET /info` - Get information about the data warehouse schema

### Views (No Auth Required)
- `GET /views` - List all views
- `GET /views/predefined` - List predefined views with descriptions
- `POST /views` - Create a custom view
- `GET /views/{view_name}` - Get the definition of a view

### Queries (No Auth Required)
- `POST /query` - Execute a SQL query

### AI Agents (🔒 Authentication Required)
- `POST /ask` - Ask a natural language question
- `POST /views/natural-language` - Create a view from natural language description

### Example: Auto-update via API

```bash
curl -X POST http://localhost:8000/download/auto-update \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{"days": 7, "format": "yaml"}'
```

## Player Registry Integration

CricketLogic integrates with the [Cricsheet Player Registry](https://cricsheet.org/register/) to provide accurate player identification and name resolution.

### Features

- **17,550+ players** with unique identifiers
- **8,766 name variations** for accurate matching
- **12 external data sources** (ESPNcricinfo, CricketArchive, BCCI, etc.)
- **Automatic name matching** links match data to registry

### Database Tables

- `player_registry` - Main registry with identifiers and external keys
- `player_names` - All name variations for each player
- `players` - Match participants with `registry_identifier` column linking to registry

### Usage

```python
from cricketlogic import CricketDB

db = CricketDB()

# Query with registry information
results = db.query("""
    SELECT
        p.name,
        pr.unique_name,
        pr.key_cricinfo,
        COUNT(*) as matches_played
    FROM players p
    LEFT JOIN player_registry pr ON p.registry_identifier = pr.identifier
    GROUP BY p.name, pr.unique_name, pr.key_cricinfo
""")
```

### Matching Statistics

After ingesting matches and downloading the registry, the system reports:
- Total players in registry
- Name variations available
- Percentage of players matched to registry identifiers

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

### Code

MIT. See the `LICENSE` file.

### Data

The match data and player register CricketLogic downloads come from [Cricsheet](https://cricsheet.org/) and are not covered by the MIT licence above. Cricsheet publishes most of its data under the [Open Data Commons Attribution License (ODC-BY 1.0)](https://opendatacommons.org/licenses/by/1.0/), and the XML match data alone under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/). Both allow sharing and adapting the data, including commercially, as long as you attribute it.

If you publish a product, dashboard, dataset or database built on Cricsheet data, include an attribution such as:

> Data from [Cricsheet](https://cricsheet.org/), used under the Open Data Commons Attribution License.

For redistribution, also make the licence clear to whoever receives the data and keep any notices on the original dataset. See [Data sources and licensing](documentation/docs/user-guide/data-sources-licensing.md) for the full picture, and check [cricsheet.org/licensing](https://cricsheet.org/licensing/) for the current terms.
