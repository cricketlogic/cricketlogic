# Installation

Detailed installation instructions for CricketLogic.

## System Requirements

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| Python | 3.11 | 3.12+ |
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
git clone https://github.com/yourusername/cricketlogic.git
cd cricketlogic

# Install dependencies
uv sync
```

### Using pip

If you prefer pip:

```bash
# Clone the repository
git clone https://github.com/yourusername/cricketlogic.git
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

## Next Steps

- [Configure AI agents](configuration.md) for natural language queries
- [Download cricket data](../user-guide/downloading-data.md) from Cricsheet.org
