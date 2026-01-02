# CricketLogic

**A DuckDB-based cricket data warehouse for ingesting and analyzing Cricsheet data.**

CricketLogic is a Python library that makes it easy to work with cricket match data. It ingests ball-by-ball match data from [Cricsheet](https://cricsheet.org) into DuckDB, providing powerful SQL querying capabilities and AI-powered natural language queries.

## Key Features

- **Data Ingestion**: Automatically download and ingest cricket match data from Cricsheet.org
- **DuckDB Backend**: Fast, embedded analytical database optimized for cricket analytics
- **Predefined Views**: Ready-to-use analytical views for batting, bowling, partnerships, and fantasy points
- **Natural Language Queries**: Ask questions in plain English using AI agents (Claude or OpenAI)
- **REST API**: Full-featured web service for programmatic access
- **CLI Tools**: Command-line interface for all operations
- **Player Registry**: Integration with Cricsheet's player registry for accurate player identification

## Quick Start

Get up and running in 30 seconds:

```bash
# Clone and setup
git clone https://github.com/yourusername/cricketlogic.git
cd cricketlogic

# Complete setup + download sample data
make setup-fresh

# Start development servers
make dev

# Open http://localhost:5173 in your browser
```

## Example Usage

### Command Line

```bash
# Download recent cricket matches
uv run cricketlogic download auto-update --days 7

# Query data with SQL
uv run cricketlogic query "SELECT * FROM matches LIMIT 10"

# Ask natural language questions
uv run cricketlogic ask "Who are the top batsmen in ODI World Cup?"
```

### Python API

```python
from cricketlogic import CricketDB

db = CricketDB()

# Query data
results = db.query("""
    SELECT batsman, SUM(runs) as total_runs
    FROM batting_performance
    WHERE match_type = 'ODI'
    GROUP BY batsman
    ORDER BY total_runs DESC
    LIMIT 10
""")
```

### REST API

```bash
# Execute a SQL query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT * FROM matches LIMIT 5"}'
```

## Data Sources

CricketLogic uses data from [Cricsheet.org](https://cricsheet.org), which provides:

- **20,000+** cricket matches
- Ball-by-ball delivery data
- Test, ODI, T20, and other formats
- Men's and women's cricket
- International and domestic competitions

## Documentation Sections

<div class="grid cards" markdown>

-   :material-rocket-launch: **Getting Started**

    ---

    Set up CricketLogic and get your first queries running

    [:octicons-arrow-right-24: Quick Start](getting-started/quickstart.md)

-   :material-book-open-variant: **User Guide**

    ---

    Learn how to download data, run queries, and work with views

    [:octicons-arrow-right-24: User Guide](user-guide/downloading-data.md)

-   :material-code-tags: **Reference**

    ---

    Complete API documentation for CLI, Python, and REST interfaces

    [:octicons-arrow-right-24: Reference](reference/cli.md)

-   :material-cog: **Advanced**

    ---

    Player registry, authentication, and advanced features

    [:octicons-arrow-right-24: Advanced](advanced/player-registry.md)

</div>

## License

CricketLogic is released under the MIT License.
