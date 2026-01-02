# Fantasy Points

CricketLogic includes a fantasy cricket scoring system for analyzing player performance.

## Overview

The `fantasy_points` view calculates fantasy cricket points based on:

- Batting runs and milestones
- Boundary bonuses (fours and sixes)
- Bowling wickets
- Dismissal penalties

## Scoring System

### Batting Points

| Event | Points |
|-------|--------|
| Run scored | 1 |
| Four hit | 1 (bonus) |
| Six hit | 2 (bonus) |
| 30 runs (milestone) | 4 |
| 50 runs (milestone) | 8 |
| 100 runs (milestone) | 16 |
| Dismissal | -2 |

### Bowling Points

| Event | Points |
|-------|--------|
| Wicket (bowled) | 25 |
| Wicket (caught) | 25 |
| Wicket (LBW) | 25 |
| Wicket (stumped) | 25 |
| Wicket (hit wicket) | 25 |

!!! note
    Run outs are not credited to bowlers.

## Using the Fantasy Points View

### Query Fantasy Scores

```sql
-- Top fantasy performers in IPL
SELECT player, team, total_fantasy_points
FROM fantasy_points
WHERE competition = 'IPL'
ORDER BY total_fantasy_points DESC
LIMIT 20;
```

### Batting-Focused Scoring

```sql
-- Best batting fantasy scores
SELECT player, team,
       batting_points,
       four_points,
       six_points,
       milestone_bonus,
       total_fantasy_points
FROM fantasy_points
WHERE match_type = 'T20'
  AND batting_points > 0
ORDER BY total_fantasy_points DESC
LIMIT 10;
```

### Format Comparison

```sql
-- Compare fantasy performance across formats
SELECT match_type,
       AVG(total_fantasy_points) as avg_points,
       MAX(total_fantasy_points) as max_points
FROM fantasy_points
GROUP BY match_type
ORDER BY avg_points DESC;
```

## Custom Scoring Systems

Create custom scoring views for different fantasy platforms:

### Dream11 Style Scoring

```sql
CREATE VIEW dream11_points AS
SELECT
    d.batsman as player,
    i.team,
    m.match_type,
    m.competition,
    -- Runs
    SUM(d.runs_batsman) as run_points,
    -- Boundaries
    SUM(CASE WHEN d.runs_total = 4 THEN 1 ELSE 0 END) as four_bonus,
    SUM(CASE WHEN d.runs_total = 6 THEN 2 ELSE 0 END) as six_bonus,
    -- Strike rate bonus (T20 only, 10+ balls)
    CASE
        WHEN m.match_type = 'T20' AND COUNT(*) >= 10 THEN
            CASE
                WHEN (SUM(d.runs_batsman) * 100.0 / COUNT(*)) >= 170 THEN 6
                WHEN (SUM(d.runs_batsman) * 100.0 / COUNT(*)) >= 150 THEN 4
                WHEN (SUM(d.runs_batsman) * 100.0 / COUNT(*)) >= 130 THEN 2
                WHEN (SUM(d.runs_batsman) * 100.0 / COUNT(*)) < 60 THEN -6
                WHEN (SUM(d.runs_batsman) * 100.0 / COUNT(*)) < 70 THEN -4
                ELSE 0
            END
        ELSE 0
    END as strike_rate_bonus,
    -- Milestones
    CASE
        WHEN SUM(d.runs_batsman) >= 100 THEN 16
        WHEN SUM(d.runs_batsman) >= 50 THEN 8
        WHEN SUM(d.runs_batsman) >= 30 THEN 4
        ELSE 0
    END as milestone_bonus
FROM deliveries d
JOIN innings i ON d.inning_id = i.inning_id
JOIN matches m ON i.match_id = m.match_id
WHERE d.batsman IS NOT NULL
GROUP BY d.batsman, i.team, m.match_type, m.competition, m.match_id;
```

### Economy Rate Bonuses

```sql
CREATE VIEW bowling_fantasy AS
SELECT
    d.bowler as player,
    i.team,
    m.match_type,
    -- Wickets
    SUM(CASE WHEN d.wicket IS NOT NULL AND d.wicket->>'kind' IN
        ('bowled', 'caught', 'lbw', 'stumped', 'hit wicket')
        THEN 25 ELSE 0 END) as wicket_points,
    -- Economy bonus (min 12 balls)
    CASE
        WHEN COUNT(*) >= 12 THEN
            CASE
                WHEN (SUM(d.runs_total) * 6.0 / COUNT(*)) < 5 THEN 6
                WHEN (SUM(d.runs_total) * 6.0 / COUNT(*)) < 6 THEN 4
                WHEN (SUM(d.runs_total) * 6.0 / COUNT(*)) < 7 THEN 2
                WHEN (SUM(d.runs_total) * 6.0 / COUNT(*)) >= 10 THEN -4
                WHEN (SUM(d.runs_total) * 6.0 / COUNT(*)) >= 11 THEN -6
                ELSE 0
            END
        ELSE 0
    END as economy_bonus,
    -- Multi-wicket haul bonus
    CASE
        WHEN SUM(CASE WHEN d.wicket IS NOT NULL THEN 1 ELSE 0 END) >= 5 THEN 16
        WHEN SUM(CASE WHEN d.wicket IS NOT NULL THEN 1 ELSE 0 END) >= 4 THEN 8
        WHEN SUM(CASE WHEN d.wicket IS NOT NULL THEN 1 ELSE 0 END) >= 3 THEN 4
        ELSE 0
    END as haul_bonus
FROM deliveries d
JOIN innings i ON d.inning_id = i.inning_id
JOIN matches m ON i.match_id = m.match_id
WHERE d.bowler IS NOT NULL
GROUP BY d.bowler, i.team, m.match_type, m.competition, m.match_id;
```

## Analysis Examples

### Consistent Performers

```sql
-- Players with consistent fantasy scores
WITH match_scores AS (
    SELECT player, team, match_type,
           total_fantasy_points,
           ROW_NUMBER() OVER (PARTITION BY player ORDER BY total_fantasy_points DESC) as rn
    FROM fantasy_points
    WHERE match_type = 'T20'
)
SELECT player, team,
       AVG(total_fantasy_points) as avg_points,
       STDDEV(total_fantasy_points) as stddev_points,
       COUNT(*) as matches
FROM match_scores
GROUP BY player, team
HAVING COUNT(*) >= 10
ORDER BY avg_points DESC
LIMIT 10;
```

### Value Picks (High Points per Match)

```sql
-- Best fantasy value by competition
SELECT player, team, competition,
       AVG(total_fantasy_points) as avg_points,
       COUNT(*) as matches
FROM fantasy_points
WHERE match_type = 'T20'
GROUP BY player, team, competition
HAVING COUNT(*) >= 5
ORDER BY avg_points DESC
LIMIT 20;
```

### Format Specialists

```sql
-- Players who score better in specific formats
WITH format_avg AS (
    SELECT player,
           AVG(CASE WHEN match_type = 'T20' THEN total_fantasy_points END) as t20_avg,
           AVG(CASE WHEN match_type = 'ODI' THEN total_fantasy_points END) as odi_avg,
           COUNT(CASE WHEN match_type = 'T20' THEN 1 END) as t20_matches,
           COUNT(CASE WHEN match_type = 'ODI' THEN 1 END) as odi_matches
    FROM fantasy_points
    GROUP BY player
    HAVING COUNT(*) >= 20
)
SELECT player,
       t20_avg,
       odi_avg,
       t20_avg - odi_avg as t20_specialist_score
FROM format_avg
WHERE t20_matches >= 10 AND odi_matches >= 10
ORDER BY t20_specialist_score DESC
LIMIT 10;
```

## Python Integration

### Calculate Fantasy Scores

```python
from cricketlogic import CricketDB

db = CricketDB()

# Get top fantasy performers
results = db.query("""
    SELECT player, team, competition,
           SUM(total_fantasy_points) as total_points,
           COUNT(*) as matches,
           AVG(total_fantasy_points) as avg_points
    FROM fantasy_points
    WHERE competition = 'IPL'
    GROUP BY player, team, competition
    ORDER BY total_points DESC
    LIMIT 10
""")

for row in results:
    print(f"{row[0]} ({row[1]}): {row[3]} points in {row[4]} matches")

db.close()
```

### Team Builder

```python
def build_fantasy_team(db, competition, budget=100):
    """Build a fantasy team based on value (points per cost unit)."""
    # This is a simplified example - real implementations
    # would include player costs and team constraints

    batsmen = db.query(f"""
        SELECT player, team, AVG(total_fantasy_points) as avg_points
        FROM fantasy_points
        WHERE competition = '{competition}'
          AND batting_points > 0
        GROUP BY player, team
        HAVING COUNT(*) >= 5
        ORDER BY avg_points DESC
        LIMIT 5
    """)

    bowlers = db.query(f"""
        SELECT player, team, AVG(total_fantasy_points) as avg_points
        FROM fantasy_points
        WHERE competition = '{competition}'
          AND batting_points = 0
        GROUP BY player, team
        HAVING COUNT(*) >= 5
        ORDER BY avg_points DESC
        LIMIT 5
    """)

    return {"batsmen": batsmen, "bowlers": bowlers}
```

## See Also

- [Data Model](../reference/data-model.md)
- [Working with Views](../user-guide/views.md)
- [Querying Data](../user-guide/querying-data.md)
