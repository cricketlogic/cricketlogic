# Working with Views

CricketLogic provides predefined analytical views and supports custom view creation.

## Predefined Views

CricketLogic comes with ready-to-use views for common cricket analytics:

| View | Description |
|------|-------------|
| `batting_performance` | Comprehensive batting statistics |
| `bowling_performance` | Detailed bowling statistics |
| `partnerships` | Partnership data between batsmen |
| `match_summary` | Summary information for each match |
| `fantasy_points` | Fantasy cricket points calculation |

### Listing Views

```bash
# List all views
uv run cricketlogic views list

# List predefined views with descriptions
uv run cricketlogic views predefined
```

### View Details

```bash
# Show view definition
uv run cricketlogic views show batting_performance
```

## Using Predefined Views

### batting_performance

Contains comprehensive batting statistics:

```sql
SELECT batsman, team, runs, balls_faced, strike_rate, fours, sixes
FROM batting_performance
WHERE match_type = 'T20' AND runs >= 50
ORDER BY strike_rate DESC
LIMIT 10;
```

Columns include:

- `batsman`, `team`, `match_id`, `date`
- `runs`, `balls_faced`, `strike_rate`
- `fours`, `sixes`, `dot_balls`
- `match_type`, `competition`, `gender`

### bowling_performance

Detailed bowling statistics:

```sql
SELECT bowler, team, wickets, economy_rate, average
FROM bowling_performance
WHERE match_type = 'Test' AND wickets >= 5
ORDER BY wickets DESC;
```

Columns include:

- `bowler`, `team`, `match_id`, `date`
- `overs`, `maidens`, `runs_conceded`, `wickets`
- `economy_rate`, `average`, `strike_rate`
- `match_type`, `competition`, `gender`

### partnerships

Partnership data between batting pairs:

```sql
SELECT batsman1, batsman2, runs, balls, team
FROM partnerships
WHERE runs >= 100
ORDER BY runs DESC
LIMIT 10;
```

### match_summary

High-level match information:

```sql
SELECT date, teams, winner, win_margin, venue
FROM match_summary
WHERE competition = 'IPL'
ORDER BY date DESC
LIMIT 10;
```

### fantasy_points

Fantasy cricket scoring:

```sql
SELECT player, team, total_fantasy_points, batting_points, bowling_points
FROM fantasy_points
WHERE competition = 'ICC World Cup'
ORDER BY total_fantasy_points DESC
LIMIT 20;
```

## Creating Custom Views

### Using SQL

```bash
# Create a custom view
uv run cricketlogic views create my_view "SELECT * FROM matches WHERE match_type = 'Test'"
```

```python
from cricketlogic import CricketDB

db = CricketDB()
db.create_custom_view(
    "high_scorers",
    """
    SELECT batsman, team, AVG(runs) as avg_runs
    FROM batting_performance
    WHERE runs >= 50
    GROUP BY batsman, team
    HAVING COUNT(*) >= 5
    """
)
```

### Using Natural Language

Create views from descriptions (requires AI configuration):

```bash
# CLI
uv run cricketlogic views create-nl "Show me batsmen with strike rate above 150 in T20 matches"
```

```bash
# REST API
curl -X POST http://localhost:8000/views/natural-language \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{"description": "Batsmen with strike rate above 150 in T20"}'
```

## Example Queries with Views

### Top Performers by Format

```sql
-- Best Test batsmen by average
SELECT batsman,
       SUM(runs) as total_runs,
       COUNT(*) as innings,
       ROUND(AVG(runs), 2) as average
FROM batting_performance
WHERE match_type = 'Test'
GROUP BY batsman
HAVING COUNT(*) >= 20
ORDER BY average DESC
LIMIT 10;
```

### Economy Rate Leaders

```sql
-- Best T20 economy rates
SELECT bowler,
       SUM(runs_conceded) / (SUM(balls_bowled) / 6.0) as economy,
       SUM(wickets) as wickets
FROM bowling_performance
WHERE match_type = 'T20'
GROUP BY bowler
HAVING SUM(balls_bowled) >= 120  -- Min 20 overs
ORDER BY economy ASC
LIMIT 10;
```

### Recent Form Analysis

```sql
-- Batting form in last 10 matches
SELECT batsman,
       AVG(runs) as avg_runs,
       MAX(runs) as highest,
       COUNT(CASE WHEN runs >= 50 THEN 1 END) as fifties
FROM batting_performance
WHERE date >= CURRENT_DATE - INTERVAL '90 days'
GROUP BY batsman
HAVING COUNT(*) >= 5
ORDER BY avg_runs DESC
LIMIT 10;
```

### Head-to-Head Analysis

```sql
-- Batsman vs specific bowler
SELECT bp.batsman,
       COUNT(*) as deliveries,
       SUM(CASE WHEN d.wicket_type IS NOT NULL THEN 1 ELSE 0 END) as dismissals,
       SUM(d.runs_batter) as runs_scored
FROM deliveries d
JOIN batting_performance bp ON d.match_id = bp.match_id AND d.batter = bp.batsman
WHERE d.bowler = 'JJ Bumrah'
GROUP BY bp.batsman
HAVING COUNT(*) >= 20
ORDER BY dismissals DESC;
```

## Managing Views

### List Views

```python
db = CricketDB()
views = db.list_views()
for view in views:
    print(view)
```

### Get View Definition

```python
definition = db.get_view_definition("batting_performance")
print(definition)
```

### Drop Custom View

```sql
DROP VIEW IF EXISTS my_custom_view;
```

## Best Practices

1. **Use views for repeated queries** - Save complex queries as views
2. **Filter within views** - Add WHERE clauses when creating views for specific use cases
3. **Combine views with filters** - Query views with additional filters
4. **Name views descriptively** - Use clear names like `t20_high_scorers`

## Next Steps

- [Use natural language queries](natural-language.md)
- [Explore the data model](../reference/data-model.md)
- [Calculate fantasy points](../advanced/fantasy-points.md)
