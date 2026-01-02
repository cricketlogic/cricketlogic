# Downloading Data

CricketLogic includes an automatic downloader that fetches match data directly from [Cricsheet.org](https://cricsheet.org).

## Quick Start

Download recent matches to get started:

```bash
# Download matches from the last 7 days
uv run cricketlogic download auto-update --days 7
```

## Download Commands

### Auto-Update (Recommended)

The `auto-update` command is the recommended way to keep your database current:

```bash
# Download recent matches (default: last 7 days)
uv run cricketlogic download auto-update

# Specify time range
uv run cricketlogic download auto-update --days 30

# Include player registry update
uv run cricketlogic download auto-update --days 7
```

This command:

1. Downloads matches from the specified time period
2. Updates the player registry
3. Ingests new data into DuckDB
4. Skips already-imported matches

### Download All Matches

For a complete historical dataset:

```bash
# Download all available matches (20,000+, ~100MB)
uv run cricketlogic download all
```

!!! warning "Large Download"
    The full dataset is approximately 100MB compressed and includes 20,000+ matches. This may take several minutes.

### Download Recent Matches

Get only recent matches without the full auto-update:

```bash
# Last 7 days
uv run cricketlogic download recent --days 7

# Last 30 days
uv run cricketlogic download recent --days 30
```

### Download by Match Type

Filter downloads by cricket format:

```bash
# ODI matches only
uv run cricketlogic download by-type odi

# T20 matches
uv run cricketlogic download by-type t20

# Test matches
uv run cricketlogic download by-type test
```

Available match types:

- `test` - Test matches
- `odi` - One Day Internationals
- `t20` - T20 Internationals
- `t20s` - Domestic T20 leagues

### Download by Competition

Get matches from specific competitions:

```bash
# Indian Premier League
uv run cricketlogic download by-competition ipl

# Big Bash League
uv run cricketlogic download by-competition bbl

# The Ashes
uv run cricketlogic download by-competition ashes
```

Popular competitions:

| Code | Competition |
|------|-------------|
| `ipl` | Indian Premier League |
| `bbl` | Big Bash League |
| `psl` | Pakistan Super League |
| `cpl` | Caribbean Premier League |
| `the_hundred` | The Hundred |
| `wc` | ICC World Cup |
| `wt20` | ICC T20 World Cup |

### Download Player Registry

The player registry provides accurate player identification:

```bash
uv run cricketlogic download registry
```

This downloads:

- 17,550+ unique player identifiers
- 8,766 name variations
- Links to 12 external data sources

## Format Options

Data can be downloaded in YAML or JSON format:

```bash
# YAML format (default)
uv run cricketlogic download auto-update --format yaml

# JSON format
uv run cricketlogic download auto-update --format json --days 30
```

## Ingesting Local Files

If you have YAML files from Cricsheet:

```bash
# Ingest from a directory
uv run cricketlogic ingest /path/to/yaml/files

# Ingest recursively
uv run cricketlogic ingest /path/to/data --recursive
```

## Recommended Workflow

### Initial Setup

```bash
# 1. Download all historical data (one-time)
uv run cricketlogic download all

# 2. Download player registry (one-time)
uv run cricketlogic download registry
```

### Regular Updates

```bash
# Run weekly to stay current
uv run cricketlogic download auto-update --days 7
```

## Data Storage

Downloaded data is stored in:

- **Raw files**: `~/.cricketlogic/data/` (configurable)
- **Database**: `cricket.duckdb` (current directory or configured path)

## Checking Data Status

View information about your current dataset:

```bash
# Show database statistics
uv run cricketlogic info

# Count matches by type
uv run cricketlogic query "SELECT match_type, COUNT(*) FROM matches GROUP BY match_type"
```

## Next Steps

- [Query your data](querying-data.md) using SQL
- [Work with views](views.md) for pre-built analytics
- [Use natural language](natural-language.md) to ask questions
