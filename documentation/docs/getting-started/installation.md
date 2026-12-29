# Installation

Detailed installation instructions for CricketLogic.

## System Requirements

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| Python | 3.11 | 3.12 |
| RAM | 4 GB | 8 GB+ |
| Disk Space | 500 MB | 2 GB+ |
| Node.js | 18.x | 20.x+ |

## Installing Dependencies

### Using uv (Recommended)

[uv](https://docs.astral.sh/uv/) is a fast Python package manager that CricketLogic uses by default.

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
git clone https://github.com/cricketlogic/cricketlogic.git
cd cricketlogic

# Install dependencies
uv sync
```

### Using pip

If you prefer pip:

```bash
# Clone the repository
git clone https://github.com/cricketlogic/cricketlogic.git
cd cricketlogic

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e .
```

## Frontend Installation

The web UI is optional but provides a nice interface for exploring data.

```bash
cd cricketlogic-ui
npm install
```

## Database Location

By default, CricketLogic creates a DuckDB database file at `cricket.duckdb` in the current directory. You can specify a different location:

```bash
# Using environment variable
export CRICKETLOGIC_DB_PATH=/path/to/database.duckdb

# Or pass it directly to CricketDB
from cricketlogic import CricketDB
db = CricketDB(db_path="/path/to/database.duckdb")
```

## Verifying Installation

Run these commands to verify everything is working:

```bash
# Check CLI is available
uv run cricketlogic --help

# Check database info
uv run cricketlogic info

# Run a simple query (after ingesting data)
uv run cricketlogic query "SELECT 1 as test"
```

## Development Dependencies

For development, install additional dependencies:

```bash
# Using uv
uv sync --group dev

# Or using pip
pip install -e ".[dev]"
```

This includes:

- **pytest**: Testing framework
- **ruff**: Linting and formatting
- **mypy**: Type checking

## Troubleshooting

### Common Issues

**uv command not found**

Make sure uv is in your PATH:
```bash
export PATH="$HOME/.cargo/bin:$PATH"
```

**DuckDB import error**

Ensure you have a compatible DuckDB version:
```bash
uv run python -c "import duckdb; print(duckdb.__version__)"
```

**Frontend build fails**

Clear npm cache and reinstall:
```bash
cd cricketlogic-ui
rm -rf node_modules package-lock.json
npm install
```

**Dependency installation fails**

Check that your Python version is 3.11 or 3.12 with `uv run python --version`, delete the `.venv` folder and run `uv sync --python 3.12` again, and note the first package that fails if it still does not work.

**The build cannot find the source data**

Run `make data-sample` to download the recent sample data, or `uv run cricketlogic download all` (or `make data-full`) for the full data set. Run the command from the repository root. If you are loading local YAML files instead, use `uv run cricketlogic ingest <directory>`.

**A query returns no rows**

Check that team, player and competition names match the data, remove filters one at a time, and confirm the database build finished without errors.

**DuckDB reports a locked or missing database**

Close other processes using the database and check `DB_PATH`. It defaults to `cricket.duckdb` in the repository root, so check that file exists and is writable, and rebuild the database if the file is corrupt.

**AI questions fail but data queries work**

`make dev` still starts without `CRICKETLOGIC_API_TOKEN` or `GOOGLE_CLIENT_ID`, and prints a warning, but the AI agent features stay off. Set `CRICKETLOGIC_API_TOKEN` or `GOOGLE_CLIENT_ID` and restart `make dev`.

**Still stuck**

Open an issue with your operating system, Python version, the command you ran, a small example and the full error message. Run `make info` and `uv run cricketlogic info` and include their output, removing any credentials first.

## Next Steps

- [Configure AI agents](configuration.md) for natural language queries
- [Download cricket data](../user-guide/downloading-data.md) from Cricsheet.org
