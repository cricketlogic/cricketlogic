# REST API Reference

Complete REST API reference for the CricketLogic web service.

## Base URL

```
http://localhost:8000
```

## Authentication

Endpoints that run SQL, change data or call the AI agents require a bearer token:

| Endpoint | Authentication |
|----------|----------------|
| `POST /query` | Required |
| `POST /views` | Required |
| `POST /download/auto-update` | Required |
| `/ask` | Required |
| `/views/natural-language` | Required |
| All other (read-only) endpoints | Not required |

### Bearer Token

```bash
curl -H "Authorization: Bearer your-token" http://localhost:8000/ask
```

### Google OAuth

```bash
curl -H "Authorization: Bearer google-id-token" http://localhost:8000/ask
```

---

## Health Check

### GET /health

Health check endpoint.

**Response:**

```json
{
  "status": "ok",
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

---

## Schema & Metadata

### GET /tables

List all tables in the database.

**Response:**

```json
{
  "tables": [
    "matches",
    "innings",
    "deliveries",
    "players",
    "teams",
    "player_registry",
    "player_names"
  ]
}
```

---

### GET /schema/{table_name}

Get the schema of a specific table.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `table_name` | path | Name of the table |

**Response:**

```json
{
  "table": "matches",
  "schema": [
    {"name": "match_id", "type": "VARCHAR", "null": "NO", "key": "PRI", "default": null, "extra": null},
    {"name": "match_type", "type": "VARCHAR", "null": "YES", "key": null, "default": null, "extra": null}
  ]
}
```

---

### GET /info

Get information about the data warehouse.

**Response:**

```json
{
  "tables": ["matches", "innings", "deliveries", "players", "teams"],
  "views": ["batting_performance", "bowling_performance", "partnerships", "match_summary", "fantasy_points"],
  "total_matches": 20450,
  "total_players": 15230,
  "schema_info": "Cricket Data Warehouse Schema:\n..."
}
```

---

## Queries

### POST /query

Execute a SQL query against the database.

**Request Body:**

```json
{
  "sql": "SELECT * FROM matches LIMIT 10"
}
```

**Response:**

```json
{
  "columns": ["match_id", "match_type", "competition", "venue"],
  "results": [
    {"match_id": "123456", "match_type": "ODI", "competition": "ICC World Cup", "venue": "Lords"}
  ],
  "row_count": 10,
  "execution_time_ms": 12.5
}
```

**Error Response (400):**

```json
{
  "detail": "SQL syntax error: ..."
}
```

**Example:**

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT * FROM matches LIMIT 5"}'
```

---

### POST /ask

Ask a natural language question about the cricket data.

**Authentication:** Required

**Request Body:**

```json
{
  "question": "Who are the top batsmen in ODI World Cup?"
}
```

**Response:**

```json
{
  "answer": "The top batsmen in the ODI World Cup by total runs are...",
  "sql": "SELECT batsman, SUM(runs_scored) as total_runs FROM batting_performance WHERE competition LIKE '%World Cup%' GROUP BY batsman ORDER BY total_runs DESC LIMIT 10",
  "results": [
    {"batsman": "SR Tendulkar", "total_runs": 2278}
  ],
  "note": null
}
```

**Example:**

```bash
curl -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{"question": "Who scored the most runs in IPL?"}'
```

---

## Views

### GET /views

List all views in the database.

**Response:**

```json
{
  "views": [
    "batting_performance",
    "bowling_performance",
    "partnerships",
    "match_summary",
    "fantasy_points"
  ]
}
```

---

### GET /views/predefined

List predefined views with descriptions.

**Response:**

```json
{
  "views": [
    {
      "name": "batting_performance",
      "description": "Batting statistics including runs, average, strike rate, etc.",
      "columns": ["batsman", "team", "match_type", "runs_scored", "strike_rate"]
    },
    {
      "name": "bowling_performance",
      "description": "Bowling statistics including wickets, economy, average, etc.",
      "columns": ["bowler", "team", "match_type", "wickets_taken", "economy_rate"]
    }
  ]
}
```

---

### POST /views

Create a custom view.

**Request Body:**

```json
{
  "name": "high_scorers",
  "sql": "SELECT * FROM batting_performance WHERE runs_scored > 100"
}
```

**Response:**

```json
{
  "message": "View 'high_scorers' created successfully"
}
```

**Example:**

```bash
curl -X POST http://localhost:8000/views \
  -H "Content-Type: application/json" \
  -d '{"name": "test_view", "sql": "SELECT * FROM matches WHERE match_type = '\''Test'\''"}'
```

---

### POST /views/natural-language

Create a view from a natural language description.

**Authentication:** Required

**Request Body:**

```json
{
  "description": "Batsmen with strike rate above 150 in T20 matches"
}
```

**Response:**

```json
{
  "view_name": "nl_high_strike_rate_t20",
  "sql": "SELECT batsman, team, strike_rate FROM batting_performance WHERE match_type = 'T20' AND strike_rate > 150",
  "message": "View created successfully"
}
```

---

### GET /views/{view_name}

Get the SQL definition of a view.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `view_name` | path | Name of the view |

**Response:**

```json
{
  "name": "batting_performance",
  "definition": "SELECT d.batsman, i.team, ..."
}
```

**Error Response (404):**

```json
{
  "detail": "View 'unknown_view' not found"
}
```

---

## Data Management

### POST /download/auto-update

Auto-update the database with recent matches from cricsheet.org.

**Request Body:**

```json
{
  "days": 7,
  "format": "yaml"
}
```

**Parameters:**

| Parameter | Type | Default | Valid Values |
|-----------|------|---------|--------------|
| `days` | integer | 7 | 2, 7, 30 |
| `format` | string | "yaml" | "yaml", "json" |

**Response:**

```json
{
  "status": "success",
  "new_matches": 45,
  "total_matches": 20495,
  "message": "Successfully downloaded and ingested 45 new matches from the last 7 days"
}
```

**Example:**

```bash
curl -X POST http://localhost:8000/download/auto-update \
  -H "Content-Type: application/json" \
  -d '{"days": 7, "format": "yaml"}'
```

---

## Error Responses

All endpoints may return error responses:

### 400 Bad Request

```json
{
  "detail": "SQL syntax error near 'SELEC'"
}
```

### 401 Unauthorized

```json
{
  "detail": "Bearer token required"
}
```

### 404 Not Found

```json
{
  "detail": "View 'unknown' not found"
}
```

### 500 Internal Server Error

```json
{
  "detail": "Download failed: Connection timeout"
}
```

---

## CORS

By default the API allows cross-origin requests from:

- `http://localhost:5173`
- `http://localhost:5174`
- `http://localhost:5175`
- `http://localhost:5176`

Set `CRICKETLOGIC_CORS_ORIGINS` to a comma-separated list to change it (`*` is
ignored). Only `GET`/`POST` with the `Authorization` and `Content-Type`
headers are allowed, and credentials (cookies) are not, since the API
authenticates with the `Authorization` header.

---

## Rate Limits

No rate limits are enforced by default. Consider implementing rate limiting for production deployments.

---

## See Also

- [CLI Reference](cli.md)
- [Python API Reference](python-api.md)
- [Authentication Guide](../advanced/authentication.md)
