# Querying Data

CricketLogic provides powerful SQL querying capabilities through DuckDB.

## Running SQL Queries

### Command Line

```bash
# Simple query
uv run cricketlogic query "SELECT * FROM matches LIMIT 10"

# Query with filters
uv run cricketlogic query "SELECT * FROM matches WHERE match_type = 'ODI'"
```

### Python API

```python
from cricketlogic import CricketDB

db = CricketDB()

# Execute a query
results = db.query("SELECT * FROM matches LIMIT 10")

# Results are returned as a list of dictionaries
for row in results:
    print(row)
```

### REST API

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT * FROM matches LIMIT 5"}'
```

## Important Filtering Criteria

For meaningful cricket analytics, always consider filtering by:

| Filter | Description | Example Values |
|--------|-------------|----------------|
| `match_type` | Format of cricket | `'Test'`, `'ODI'`, `'T20'` |
| `competition` | Tournament/series | `'ICC World Cup'`, `'IPL'` |
| `gender` | Men's or women's | `'male'`, `'female'` |

### Example: Filtered Queries

```sql
-- Top batsmen in men's ODI World Cup
SELECT batsman, SUM(runs) as total_runs
FROM batting_performance
WHERE match_type = 'ODI'
  AND competition LIKE '%World Cup%'
  AND gender = 'male'
GROUP BY batsman
ORDER BY total_runs DESC
LIMIT 10;
```

## Common Query Patterns

### Match Statistics

```sql
-- Count matches by type
SELECT match_type, COUNT(*) as match_count
FROM matches
GROUP BY match_type
ORDER BY match_count DESC;

-- Matches by venue
SELECT venue, COUNT(*) as matches
FROM matches
GROUP BY venue
ORDER BY matches DESC
LIMIT 10;
```

### Batting Analysis

```sql
-- Highest individual scores
SELECT batsman, team, runs, match_type, date
FROM batting_performance
ORDER BY runs DESC
LIMIT 10;

-- Best strike rates (min 50 balls)
SELECT batsman,
       AVG(strike_rate) as avg_sr,
       SUM(balls_faced) as total_balls
FROM batting_performance
WHERE balls_faced >= 20
GROUP BY batsman
HAVING SUM(balls_faced) >= 100
ORDER BY avg_sr DESC
LIMIT 10;

-- Century counts by player
SELECT batsman, COUNT(*) as centuries
FROM batting_performance
WHERE runs >= 100
GROUP BY batsman
ORDER BY centuries DESC
LIMIT 10;
```

### Bowling Analysis

```sql
-- Best bowling figures
SELECT bowler, team, wickets, runs_conceded, match_type
FROM bowling_performance
ORDER BY wickets DESC, runs_conceded ASC
LIMIT 10;

-- Best economy rates (min 100 balls)
SELECT bowler,
       SUM(runs_conceded) / (SUM(balls_bowled) / 6.0) as economy,
       SUM(wickets) as total_wickets
FROM bowling_performance
GROUP BY bowler
HAVING SUM(balls_bowled) >= 100
ORDER BY economy ASC
LIMIT 10;
```

### Partnership Analysis

```sql
-- Highest partnerships
SELECT batsman1, batsman2, runs, team
FROM partnerships
ORDER BY runs DESC
LIMIT 10;
```

## Using DuckDB Features

CricketLogic leverages DuckDB's analytical capabilities:

### Window Functions

```sql
-- Running total of runs by batsman
SELECT batsman, date, runs,
       SUM(runs) OVER (
         PARTITION BY batsman
         ORDER BY date
       ) as career_runs
FROM batting_performance
WHERE batsman = 'V Kohli'
ORDER BY date;
```

### CTEs (Common Table Expressions)

```sql
-- Compare batting averages across formats
WITH format_stats AS (
    SELECT batsman,
           match_type,
           AVG(runs) as avg_runs,
           COUNT(*) as innings
    FROM batting_performance
    GROUP BY batsman, match_type
    HAVING COUNT(*) >= 10
)
SELECT batsman,
       MAX(CASE WHEN match_type = 'Test' THEN avg_runs END) as test_avg,
       MAX(CASE WHEN match_type = 'ODI' THEN avg_runs END) as odi_avg,
       MAX(CASE WHEN match_type = 'T20' THEN avg_runs END) as t20_avg
FROM format_stats
GROUP BY batsman
ORDER BY test_avg DESC NULLS LAST
LIMIT 10;
```

### Aggregations

```sql
-- Statistical summary
SELECT
    COUNT(*) as total_innings,
    AVG(runs) as avg_runs,
    MEDIAN(runs) as median_runs,
    STDDEV(runs) as stddev_runs,
    MIN(runs) as min_runs,
    MAX(runs) as max_runs
FROM batting_performance
WHERE match_type = 'T20';
```

## Exporting Results

### To CSV

```bash
# Export query results to CSV
uv run cricketlogic query "SELECT * FROM matches" --output matches.csv
```

### In Python

```python
import pandas as pd
from cricketlogic import CricketDB

db = CricketDB()
results = db.query("SELECT * FROM matches")

# Convert to DataFrame
df = pd.DataFrame(results)
df.to_csv("matches.csv", index=False)
```

## Performance Tips

1. **Use LIMIT** for exploratory queries
2. **Filter early** with WHERE clauses
3. **Select specific columns** instead of `SELECT *`
4. **Use views** for complex repeated queries

```sql
-- Good: Specific and filtered
SELECT batsman, runs, strike_rate
FROM batting_performance
WHERE match_type = 'T20' AND runs >= 50
LIMIT 100;

-- Less efficient: Broad and unfiltered
SELECT * FROM batting_performance;
```

## Next Steps

- [Work with views](views.md) for pre-built analytics
- [Use natural language](natural-language.md) queries
- [Explore the data model](../reference/data-model.md)
