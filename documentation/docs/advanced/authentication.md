# Authentication

Configure authentication for the CricketLogic API.

## Overview

Endpoints that run SQL, change data or call the AI agents require a token. Read-only browsing endpoints don't.

| Feature | Authentication |
|---------|----------------|
| SQL queries (`POST /query`) | **Required** |
| Create a view (`POST /views`) | **Required** |
| List / show views (`GET /views`, `GET /views/{name}`) | Not required |
| Table schemas (`/schema`, `/tables`, `/info`) | Not required |
| Data download (`POST /download/auto-update`) | **Required** |
| Health check (`/health`) | Not required |
| Natural language queries (`/ask`) | **Required** |
| NL view creation (`/views/natural-language`) | **Required** |

## Quick Start

```bash
export CRICKETLOGIC_API_TOKEN="$(openssl rand -hex 32)"
uv run cricketlogic serve
```

```bash
curl http://localhost:8000/health
curl http://localhost:8000/tables
curl -X POST http://localhost:8000/query \
  -H "Authorization: Bearer $CRICKETLOGIC_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT * FROM matches LIMIT 5"}'
```

SQL sent to `/query`, `/views` and the agents runs with DuckDB's
`enable_external_access` off: it can read the warehouse but not local files,
URLs or extensions.

## Authentication Methods

CricketLogic supports two authentication methods:

### 1. Static Bearer Token

Simple token-based authentication.

**Configuration:**

```bash
# Via command line
uv run cricketlogic serve --api-token "your-secret-token"

# Via environment variable
export CRICKETLOGIC_API_TOKEN="your-secret-token"
uv run cricketlogic serve
```

**Client Usage:**

```bash
curl -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer your-secret-token" \
  -H "Content-Type: application/json" \
  -d '{"question": "Who are the top batsmen?"}'
```

**Python Example:**

```python
import requests

response = requests.post(
    "http://localhost:8000/ask",
    headers={"Authorization": "Bearer your-secret-token"},
    json={"question": "Top ODI batsmen?"}
)
```

### 2. Google OAuth

Authenticate using Google Sign-In tokens.

**Configuration:**

```bash
# Via command line
uv run cricketlogic serve --google-client-id "your-client-id.apps.googleusercontent.com"

# Via environment variable
export GOOGLE_CLIENT_ID="your-client-id.apps.googleusercontent.com"
uv run cricketlogic serve
```

**Client Usage:**

```bash
curl -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer <google-id-token>" \
  -H "Content-Type: application/json" \
  -d '{"question": "Who are the top batsmen?"}'
```

**Frontend Integration:**

The UI can use Google Sign-In to obtain ID tokens:

```javascript
// In cricketlogic-ui
const credential = response.credential; // Google ID token
fetch('/ask', {
    method: 'POST',
    headers: {
        'Authorization': `Bearer ${credential}`,
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({ question: 'Top batsmen?' })
});
```

## Combined Authentication

Both methods can be enabled simultaneously:

```bash
export CRICKETLOGIC_API_TOKEN="static-token"
export GOOGLE_CLIENT_ID="google-client-id"
uv run cricketlogic serve
```

When both are configured:

- Google ID tokens are validated first
- If Google validation fails, static token is checked
- Either method can successfully authenticate

## Frontend Configuration

Configure the Vue.js frontend to use authentication:

**Create `cricketlogic-ui/.env`:**

```bash
# API URL
VITE_API_URL=http://localhost:8000

# Static token authentication
VITE_API_TOKEN=your-secret-token

# Google OAuth (optional)
VITE_GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
```

## Security Considerations

### Development

For local development, simple tokens are sufficient:

```bash
export CRICKETLOGIC_API_TOKEN="dev-token-123"
```

### Production

For production deployments:

1. **Use strong tokens**: Generate cryptographically secure tokens
2. **Use HTTPS**: Always use TLS in production
3. **Consider Google OAuth**: For user-specific authentication
4. **Rotate tokens**: Regularly rotate static tokens
5. **Rate limiting**: Implement rate limiting at the proxy level

**Generate a secure token:**

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Error Responses

### 401 Unauthorized

Missing or invalid token:

```json
{
  "detail": "Bearer token required"
}
```

```json
{
  "detail": "Invalid API token"
}
```

```json
{
  "detail": "Invalid Google ID token: Token has expired"
}
```

### 503 Service Unavailable

Authentication not configured:

```json
{
  "detail": "Authentication is not configured"
}
```

## Troubleshooting

### "Bearer token required"

Ensure you're sending the Authorization header:

```bash
curl -H "Authorization: Bearer your-token" ...
```

### "Invalid API token"

Check that your token matches exactly:

```bash
echo $CRICKETLOGIC_API_TOKEN
```

### "Invalid Google ID token"

- Verify the Google Client ID matches
- Check token hasn't expired
- Ensure token was issued by Google

### "Authentication is not configured"

Start the server with authentication:

```bash
uv run cricketlogic serve --api-token "your-token"
```

## See Also

- [Configuration Guide](../getting-started/configuration.md)
- [REST API Reference](../reference/rest-api.md)
