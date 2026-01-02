# CLI Reference

Complete command-line interface reference for CricketLogic.

## Synopsis

```bash
uv run cricketlogic <command> [options]
```

## Global Options

| Option | Description | Default |
|--------|-------------|---------|
| `--db-path` | Path to DuckDB database file | `cricket.duckdb` |

## Commands

### ingest

Ingest Cricsheet YAML files into the database.

```bash
uv run cricketlogic ingest <directory> [--db-path PATH]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `directory` | Directory containing Cricsheet YAML files |

**Examples:**

```bash
# Ingest files from a directory
uv run cricketlogic ingest /path/to/yaml/files

# Ingest to a specific database
uv run cricketlogic ingest /data/matches --db-path /data/cricket.duckdb
```

---

### query

Execute a SQL query against the cricket database.

```bash
uv run cricketlogic query "<sql>" [--db-path PATH]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `sql` | SQL query to execute |

**Examples:**

```bash
# Simple query
uv run cricketlogic query "SELECT * FROM matches LIMIT 10"

# Aggregation query
uv run cricketlogic query "SELECT match_type, COUNT(*) FROM matches GROUP BY match_type"

# Query with filters
uv run cricketlogic query "SELECT * FROM batting_performance WHERE runs_scored > 100"
```

---

### ask

Ask a natural language question about the cricket data.

```bash
uv run cricketlogic ask "<question>" [--db-path PATH]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `question` | Natural language question |

**Examples:**

```bash
# Ask a question
uv run cricketlogic ask "Who are the top batsmen by runs in ODI matches?"

# Bowling statistics
uv run cricketlogic ask "Which bowlers have the best economy in T20 cricket?"
```

!!! note "AI Configuration Required"
    Requires AI provider configuration. See [Configuration](../getting-started/configuration.md).

---

### info

Get information about the data warehouse schema.

```bash
uv run cricketlogic info [--db-path PATH]
```

**Output includes:**

- All tables and their columns
- All views and their structure
- Important filtering information
- Total match and player counts

**Example:**

```bash
uv run cricketlogic info
```

---

### views

Manage database views.

```bash
uv run cricketlogic views <subcommand> [options]
```

#### views list

List all available views.

```bash
uv run cricketlogic views list
```

#### views predefined

List predefined views with descriptions.

```bash
uv run cricketlogic views predefined
```

#### views create

Create a custom view.

```bash
uv run cricketlogic views create <name> "<sql>"
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `name` | Name for the new view |
| `sql` | SQL query defining the view |

**Example:**

```bash
uv run cricketlogic views create high_scorers "SELECT * FROM batting_performance WHERE runs_scored > 50"
```

#### views create-nl

Create a view from a natural language description.

```bash
uv run cricketlogic views create-nl "<description>" [--db-path PATH]
```

**Example:**

```bash
uv run cricketlogic views create-nl "Batsmen with strike rate above 150 in T20 matches"
```

#### views show

Show the SQL definition of a view.

```bash
uv run cricketlogic views show <name>
```

**Example:**

```bash
uv run cricketlogic views show batting_performance
```

---

### download

Download matches from cricsheet.org.

```bash
uv run cricketlogic download <subcommand> [options]
```

#### download auto-update

Auto-update database with recent matches (recommended).

```bash
uv run cricketlogic download auto-update [--days DAYS] [--format FORMAT]
```

**Options:**

| Option | Description | Default | Choices |
|--------|-------------|---------|---------|
| `--days` | Days to look back | `7` | `2`, `7`, `30` |
| `--format` | File format | `yaml` | `yaml`, `json` |

**Example:**

```bash
uv run cricketlogic download auto-update --days 7
```

#### download all

Download all available matches.

```bash
uv run cricketlogic download all [--format FORMAT]
```

**Example:**

```bash
uv run cricketlogic download all
```

#### download recent

Download recently added matches.

```bash
uv run cricketlogic download recent [--days DAYS] [--format FORMAT]
```

**Example:**

```bash
uv run cricketlogic download recent --days 30
```

#### download by-type

Download matches by type.

```bash
uv run cricketlogic download by-type <match_type> [--format FORMAT]
```

**Arguments:**

| Argument | Description | Examples |
|----------|-------------|----------|
| `match_type` | Type of cricket match | `test`, `odi`, `t20`, `itt20` |

**Example:**

```bash
uv run cricketlogic download by-type odi
```

#### download by-competition

Download matches by competition.

```bash
uv run cricketlogic download by-competition <competition> [--format FORMAT]
```

**Arguments:**

| Argument | Description | Examples |
|----------|-------------|----------|
| `competition` | Competition identifier | `ipl`, `bbl`, `psl` |

**Example:**

```bash
uv run cricketlogic download by-competition ipl
```

#### download registry

Download player registry data.

```bash
uv run cricketlogic download registry
```

---

### serve

Start the web service API.

```bash
uv run cricketlogic serve [options]
```

**Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--host` | Host to bind server | `127.0.0.1` |
| `--port` | Port to bind server | `8000` |
| `--db-path` | Database file path | `cricket.duckdb` |
| `--api-token` | Bearer token for authentication | None |
| `--google-client-id` | Google OAuth client ID | None |

**Environment Variables:**

- `CRICKETLOGIC_API_TOKEN` - Alternative to `--api-token`
- `GOOGLE_CLIENT_ID` - Alternative to `--google-client-id`

**Examples:**

```bash
# Start server with token auth
uv run cricketlogic serve --api-token "my-secret-token"

# Start server on specific host/port
uv run cricketlogic serve --host 0.0.0.0 --port 8080

# Start with Google OAuth
uv run cricketlogic serve --google-client-id "your-client-id"
```

## Exit Codes

| Code | Description |
|------|-------------|
| 0 | Success |
| 1 | General error |
| 2 | Invalid arguments |

## See Also

- [Python API Reference](python-api.md)
- [REST API Reference](rest-api.md)
- [Configuration Guide](../getting-started/configuration.md)
