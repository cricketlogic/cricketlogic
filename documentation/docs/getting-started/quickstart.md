# Quick Start

Get CricketLogic up and running in under a minute.

## Prerequisites

- Python 3.11 or higher
- [uv](https://docs.astral.sh/uv/) package manager (recommended)
- Node.js 18+ (for the web UI)

## One-Command Setup

The fastest way to get started is using the Makefile:

```bash
# Clone the repository
git clone https://github.com/yourusername/cricketlogic.git
cd cricketlogic

# Complete setup (installs dependencies + downloads sample data)
make setup-fresh

# Set a token first, or set GOOGLE_CLIENT_ID for Google sign in
export CRICKETLOGIC_API_TOKEN=your-token-here

# Start both backend and frontend servers
make dev
```

Then open [http://localhost:5173](http://localhost:5173) in your browser.

## What Happens During Setup

The `make setup-fresh` command:

1. Installs Python dependencies using `uv`
2. Installs frontend dependencies using `npm`
3. Downloads recent cricket matches (last 7 days) from Cricsheet.org
4. Downloads the player registry
5. Ingests all data into DuckDB

## Manual Setup

If you prefer manual installation:

=== "Backend Only"

    ```bash
    # Install Python dependencies
    uv sync

    # Download sample data
    uv run cricketlogic download auto-update --days 7

    # Verify installation
    uv run cricketlogic info
    ```

=== "With Frontend"

    ```bash
    # Install Python dependencies
    uv sync

    # Install frontend dependencies
    cd cricketlogic-ui && npm install && cd ..

    # Download sample data
    uv run cricketlogic download auto-update --days 7

    # Start servers
    make dev
    ```

## Verify Installation

Check that everything is working:

```bash
# Show database information
uv run cricketlogic info

# Run a test query
uv run cricketlogic query "SELECT COUNT(*) FROM matches"

# List available views
uv run cricketlogic views list
```

## Next Steps

- [Download more data](../user-guide/downloading-data.md) - Get the full Cricsheet dataset
- [Query data](../user-guide/querying-data.md) - Learn SQL queries for cricket analytics
- [Configure AI agents](configuration.md) - Enable natural language queries
