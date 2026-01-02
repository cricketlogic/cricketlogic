# Natural Language Queries

CricketLogic includes AI-powered agents for natural language interaction with your cricket data.

## Overview

Two DSPy-powered agents are available:

1. **Query Agent**: Answers questions about cricket data
2. **View Creation Agent**: Creates database views from descriptions

!!! note "AI Configuration Required"
    Natural language features require AI configuration. See [Configuration](../getting-started/configuration.md) for setup instructions.

## Query Agent

Ask questions in plain English and get SQL-powered answers.

### CLI Usage

```bash
uv run cricketlogic ask "Who are the top batsmen by runs scored in ODI matches?"
```

### REST API

```bash
curl -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{"question": "Who are the top batsmen in ODI World Cup?"}'
```

### Example Questions

The query agent can handle questions like:

**Batting Questions**

- "Who scored the most runs in T20 World Cup 2024?"
- "Which batsmen have the highest strike rate in IPL?"
- "Show me players with more than 10 centuries in Test cricket"
- "What is Virat Kohli's average in ODI matches?"

**Bowling Questions**

- "Which bowlers have the best economy rate in T20 matches?"
- "Who has taken the most wickets in Test cricket?"
- "Show me bowlers with 5-wicket hauls in World Cup matches"

**Match Questions**

- "How many matches has India won against Australia?"
- "Which venue has hosted the most Test matches?"
- "Show me the highest team totals in ODI cricket"

**Statistical Questions**

- "What is the average first innings score in IPL?"
- "Which partnerships have scored more than 200 runs?"
- "Compare batting averages of Kohli and Smith in Tests"

### Response Format

The agent returns:

```json
{
  "answer": "Here are the top 10 batsmen by runs in ODI matches...",
  "sql": "SELECT batsman, SUM(runs) as total_runs FROM batting_performance WHERE match_type = 'ODI' GROUP BY batsman ORDER BY total_runs DESC LIMIT 10",
  "data": [
    {"batsman": "SR Tendulkar", "total_runs": 18426},
    {"batsman": "KC Sangakkara", "total_runs": 14234}
  ]
}
```

## View Creation Agent

Create database views using natural language descriptions.

### CLI Usage

```bash
uv run cricketlogic views create-nl "Show me batsmen with strike rate above 150 in T20 matches"
```

### REST API

```bash
curl -X POST http://localhost:8000/views/natural-language \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{"description": "Batsmen with strike rate above 150 in ODI"}'
```

### Example Descriptions

- "Create a view of all-rounders who have scored 1000+ runs and taken 50+ wickets"
- "Players who have played more than 100 international matches"
- "Bowlers with economy rate under 5.0 in powerplay overs"
- "Match results where the winning margin was less than 10 runs"

### Generated View

The agent creates a proper SQL view:

```sql
CREATE VIEW nl_high_strike_rate_t20 AS
SELECT batsman, team,
       AVG(strike_rate) as avg_strike_rate,
       SUM(runs) as total_runs,
       COUNT(*) as innings
FROM batting_performance
WHERE match_type = 'T20'
  AND strike_rate > 150
  AND balls_faced >= 10
GROUP BY batsman, team
HAVING COUNT(*) >= 5;
```

## Authentication

Natural language endpoints require authentication:

```bash
# Using Bearer token
curl -H "Authorization: Bearer your-token" ...

# Using Google Sign-In
curl -H "Authorization: Bearer google-id-token" ...
```

!!! info "No Auth for Other Endpoints"
    Standard query endpoints (`/query`, `/views`, `/tables`) work without authentication.

## Fallback Behavior

Without AI configuration, the agents use simple pattern matching:

- Limited to basic keyword detection
- May not understand complex queries
- Provides basic SQL generation

To enable full capabilities:

```bash
export CRICKETLOGIC_DSPY_MODEL="claude-3-5-sonnet-20241022"
export CRICKETLOGIC_DSPY_API_KEY="your-api-key"
```

## Tips for Better Results

### Be Specific

```
# Good
"Who scored the most runs in men's ODI World Cup 2023?"

# Less specific
"Who is the best batsman?"
```

### Include Filters

```
# Good
"Top 10 bowlers by wickets in Test matches since 2020"

# Missing context
"Top bowlers"
```

### Use Cricket Terminology

The agents understand cricket terms:

- Match types: Test, ODI, T20, T20I
- Metrics: strike rate, economy, average
- Events: century, half-century, five-wicket haul
- Competitions: World Cup, IPL, Ashes

### Specify Thresholds

```
# Good
"Batsmen averaging over 50 with at least 20 innings"

# May return noisy results
"Batsmen with high average"
```

## Supported Models

### Anthropic Claude

```bash
export CRICKETLOGIC_DSPY_MODEL="claude-3-5-sonnet-20241022"
export CRICKETLOGIC_DSPY_API_KEY="sk-ant-..."
```

Supported models:

- `claude-3-5-sonnet-20241022` (recommended)
- `claude-3-opus-20240229`
- `claude-3-haiku-20240307`

### OpenAI

```bash
export CRICKETLOGIC_DSPY_MODEL="gpt-4"
export CRICKETLOGIC_DSPY_API_KEY="sk-..."
```

Supported models:

- `gpt-4` (recommended)
- `gpt-4-turbo`
- `gpt-3.5-turbo`

## Next Steps

- [Configure AI providers](../getting-started/configuration.md)
- [Explore the data model](../reference/data-model.md)
- [Learn about authentication](../advanced/authentication.md)
