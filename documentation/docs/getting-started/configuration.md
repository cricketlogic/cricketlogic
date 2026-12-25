# Configuration

Configure CricketLogic for your environment.

## Environment Variables

CricketLogic uses environment variables for configuration:

| Variable | Description | Default |
|----------|-------------|---------|
| `CRICKETLOGIC_DB_PATH` | Path to DuckDB database file | `cricket.duckdb` |
| `CRICKETLOGIC_API_TOKEN` | Bearer token for API authentication | None |
| `CRICKETLOGIC_DSPY_MODEL` | AI model for natural language queries | None |
| `CRICKETLOGIC_DSPY_API_KEY` | API key for AI provider | None |
| `CRICKETLOGIC_DSPY_PROVIDER` | AI provider (`anthropic` or `openai`) | Auto-detected |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID | None |

## AI Configuration

Enable natural language queries by configuring an AI provider.

### Using Claude (Anthropic)

```bash
export CRICKETLOGIC_DSPY_MODEL="claude-3-5-sonnet-20241022"
export CRICKETLOGIC_DSPY_API_KEY="your-anthropic-api-key"
```

### Using OpenAI

```bash
export CRICKETLOGIC_DSPY_MODEL="gpt-4"
export CRICKETLOGIC_DSPY_API_KEY="your-openai-api-key"
```

### Manual Provider Override

The provider is auto-detected from the model name, but you can override it:

```bash
export CRICKETLOGIC_DSPY_PROVIDER="anthropic"  # or "openai"
```

!!! note "Fallback Behavior"
    Without AI configuration, natural language queries fall back to simple heuristic pattern matching, which has limited capabilities.

## API Authentication

### Static Token Authentication

Set a bearer token for API authentication:

```bash
export CRICKETLOGIC_API_TOKEN="your-secret-token"

# Start the server
uv run cricketlogic serve
```

Clients authenticate with:
```bash
curl -H "Authorization: Bearer your-secret-token" http://localhost:8000/ask
```

### Google Sign-In

Enable Google OAuth:

```bash
export GOOGLE_CLIENT_ID="your-google-client-id.apps.googleusercontent.com"
```

!!! info "Authentication Scope"
    Endpoints that run SQL or change data (`POST /query`, `POST /views`, `POST /download/auto-update`) and the AI agent endpoints (`/ask`, `/views/natural-language`) require a token. Read-only browsing endpoints don't.

## Frontend Configuration

The frontend uses Vite environment variables:

| Variable | Description |
|----------|-------------|
| `VITE_API_URL` | Backend API URL (default: `http://localhost:8000`) |
| `VITE_API_TOKEN` | Bearer token for API calls |
| `VITE_GOOGLE_CLIENT_ID` | Google OAuth client ID |

Create a `.env` file in `cricketlogic-ui/`:

```bash
# cricketlogic-ui/.env
VITE_API_URL=http://localhost:8000
VITE_API_TOKEN=your-secret-token
```

## Server Configuration

### Command Line Options

```bash
uv run cricketlogic serve \
  --host 0.0.0.0 \
  --port 8000 \
  --api-token "your-token" \
  --google-client-id "your-client-id"
```

### Running in Production

For production deployments:

```bash
# Use a proper ASGI server
uv run uvicorn cricketlogic.api:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4
```

## Makefile Configuration

The Makefile provides convenient shortcuts:

```bash
# Show all available commands
make help

# Show current environment info
make info
```

Common environment variables for make commands:

```bash
# Custom database path
export CRICKETLOGIC_DB_PATH=/data/cricket.duckdb
make dev
```

## Configuration File (Future)

!!! note "Coming Soon"
    A YAML/TOML configuration file is planned for future releases.

## Next Steps

- [Download data](../user-guide/downloading-data.md) from Cricsheet.org
- [Start querying](../user-guide/querying-data.md) your cricket data
