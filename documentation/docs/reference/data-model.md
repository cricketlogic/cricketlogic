# Data Model

Complete reference for the CricketLogic database schema.

## Overview

CricketLogic uses DuckDB to store cricket match data in a normalized schema optimized for analytics.

```
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│   matches   │────▶│   innings   │────▶│  deliveries  │
└─────────────┘     └─────────────┘     └──────────────┘
       │
       ▼
┌─────────────┐     ┌─────────────────┐
│   players   │────▶│ player_registry │
└─────────────┘     └─────────────────┘
       │                    │
       ▼                    ▼
┌─────────────┐     ┌─────────────────┐
│    teams    │     │  player_names   │
└─────────────┘     └─────────────────┘
```

## Tables

### matches

Core match information.

| Column | Type | Description |
|--------|------|-------------|
| `match_id` | VARCHAR | **Primary Key.** Unique match identifier (filename) |
| `data_version` | VARCHAR | Cricsheet data format version |
| `created` | DATE | Date the record was created |
| `revision` | INTEGER | Data revision number |
| `balls_per_over` | INTEGER | Balls per over (usually 6) |
| `city` | VARCHAR | City where match was played |
| `competition` | VARCHAR | Tournament/series name |
| `dates` | DATE[] | Array of match dates |
| `gender` | VARCHAR | `'male'` or `'female'` |
| `match_type` | VARCHAR | `'Test'`, `'ODI'`, `'T20'`, etc. |
| `match_type_number` | INTEGER | Match number in series |
| `neutral_venue` | BOOLEAN | Whether played at neutral venue |
| `overs` | INTEGER | Maximum overs per innings |
| `player_of_match` | VARCHAR[] | Player(s) of the match |
| `teams` | VARCHAR[] | Array of team names |
| `toss_decision` | VARCHAR | `'bat'` or `'field'` |
| `toss_winner` | VARCHAR | Team that won the toss |
| `toss_uncontested` | BOOLEAN | Whether toss was uncontested |
| `venue` | VARCHAR | Stadium/ground name |
| `outcome` | JSON | Match result details |

**Example Query:**

```sql
SELECT match_id, match_type, teams, venue
FROM matches
WHERE competition = 'IPL'
ORDER BY dates[1] DESC
LIMIT 10;
```

---

### innings

Innings-level data for each match.

| Column | Type | Description |
|--------|------|-------------|
| `inning_id` | VARCHAR | **Primary Key.** Format: `{match_id}_{index}` |
| `match_id` | VARCHAR | Foreign key to matches |
| `inning_number` | INTEGER | Innings sequence (1, 2, 3, 4) |
| `team` | VARCHAR | Batting team name |
| `absent_hurt` | JSON | Players absent hurt |
| `penalty_runs_pre` | INTEGER | Penalty runs before innings |
| `penalty_runs_post` | INTEGER | Penalty runs after innings |
| `declared` | BOOLEAN | Whether innings was declared |
| `forfeited` | BOOLEAN | Whether innings was forfeited |

**Example Query:**

```sql
SELECT i.team, SUM(d.runs_total) as total_runs
FROM innings i
JOIN deliveries d ON i.inning_id = d.inning_id
WHERE i.match_id = '123456'
GROUP BY i.team;
```

---

### deliveries

Ball-by-ball delivery data.

| Column | Type | Description |
|--------|------|-------------|
| `delivery_id` | VARCHAR | **Primary Key.** Format: `{inning_id}_{over}_{ball}` |
| `inning_id` | VARCHAR | Foreign key to innings |
| `over_number` | INTEGER | Over number (0-indexed) |
| `ball_number` | INTEGER | Ball within over |
| `batsman` | VARCHAR | Striker's name |
| `bowler` | VARCHAR | Bowler's name |
| `non_striker` | VARCHAR | Non-striker's name |
| `runs_batsman` | INTEGER | Runs scored by batsman |
| `runs_extras` | INTEGER | Extra runs |
| `runs_total` | INTEGER | Total runs from delivery |
| `runs_non_boundary` | BOOLEAN | Whether runs were non-boundary |
| `wicket` | JSON | Wicket details (if any) |
| `extras` | JSON | Extra details (wide, no-ball, etc.) |
| `replacements` | JSON | Player replacements |

**Wicket JSON structure:**

```json
{
  "kind": "bowled",
  "player_out": "V Kohli"
}
```

Wicket kinds: `bowled`, `caught`, `lbw`, `stumped`, `run out`, `hit wicket`, `retired hurt`, etc.

**Example Query:**

```sql
SELECT batsman, bowler, runs_batsman, wicket->>'kind' as dismissal
FROM deliveries
WHERE over_number = 0
  AND ball_number = 1
LIMIT 10;
```

---

### players

Player information from match data.

| Column | Type | Description |
|--------|------|-------------|
| `player_id` | VARCHAR | **Primary Key.** Format: `{team}_{name}` |
| `name` | VARCHAR | Player display name |
| `team` | VARCHAR | Team the player represented |
| `role` | VARCHAR | Player role (if available) |
| `registry_identifier` | VARCHAR | Foreign key to player_registry |

---

### teams

Team information.

| Column | Type | Description |
|--------|------|-------------|
| `team_id` | VARCHAR | **Primary Key.** Team name |
| `name` | VARCHAR | Team display name |
| `country` | VARCHAR | Country (if available) |

---

### player_registry

Official player registry from Cricsheet.

| Column | Type | Description |
|--------|------|-------------|
| `identifier` | VARCHAR | **Primary Key.** Unique Cricsheet ID |
| `name` | VARCHAR | Primary name |
| `unique_name` | VARCHAR | Disambiguated unique name |
| `key_cricinfo` | VARCHAR | ESPNcricinfo player ID |
| `key_cricketarchive` | VARCHAR | CricketArchive ID |
| `key_bcci` | VARCHAR | BCCI player ID |
| `key_bigbash` | VARCHAR | Big Bash League ID |
| ... | ... | Additional external identifiers |

---

### player_names

Name variations for player matching.

| Column | Type | Description |
|--------|------|-------------|
| `identifier` | VARCHAR | Foreign key to player_registry |
| `name` | VARCHAR | Name variation |

**Primary Key:** `(identifier, name)`

**Example Query:**

```sql
SELECT pn.name, pr.unique_name, pr.key_cricinfo
FROM player_names pn
JOIN player_registry pr ON pn.identifier = pr.identifier
WHERE pn.name LIKE '%Kohli%';
```

---

## Predefined Views

### batting_performance

Aggregated batting statistics.

| Column | Type | Description |
|--------|------|-------------|
| `batsman` | VARCHAR | Player name |
| `team` | VARCHAR | Team name |
| `match_type` | VARCHAR | Cricket format |
| `competition` | VARCHAR | Tournament name |
| `gender` | VARCHAR | Male/female |
| `balls_faced` | BIGINT | Total balls faced |
| `runs_scored` | BIGINT | Total runs |
| `dismissals` | BIGINT | Times out (excluding run outs) |
| `fours` | BIGINT | Boundary fours |
| `sixes` | BIGINT | Boundary sixes |
| `batting_average` | DOUBLE | Runs per dismissal |
| `strike_rate` | DOUBLE | Runs per 100 balls |

---

### bowling_performance

Aggregated bowling statistics.

| Column | Type | Description |
|--------|------|-------------|
| `bowler` | VARCHAR | Player name |
| `team` | VARCHAR | Team name |
| `match_type` | VARCHAR | Cricket format |
| `competition` | VARCHAR | Tournament name |
| `gender` | VARCHAR | Male/female |
| `innings_bowled` | BIGINT | Number of innings |
| `balls_bowled` | BIGINT | Total balls bowled |
| `runs_conceded` | BIGINT | Total runs conceded |
| `wickets_taken` | BIGINT | Total wickets |
| `bowling_average` | DOUBLE | Runs per wicket |
| `economy_rate` | DOUBLE | Runs per over |
| `bowling_strike_rate` | DOUBLE | Balls per wicket |

---

### partnerships

Batting partnership data.

| Column | Type | Description |
|--------|------|-------------|
| `team` | VARCHAR | Batting team |
| `batsman1` | VARCHAR | First batsman |
| `batsman2` | VARCHAR | Second batsman |
| `match_type` | VARCHAR | Cricket format |
| `competition` | VARCHAR | Tournament name |
| `gender` | VARCHAR | Male/female |
| `partnership_runs` | BIGINT | Total partnership runs |
| `balls_faced` | BIGINT | Balls faced together |
| `partnership_wickets` | BIGINT | Wickets lost |

---

### match_summary

High-level match information.

| Column | Type | Description |
|--------|------|-------------|
| `match_id` | VARCHAR | Unique match ID |
| `match_type` | VARCHAR | Cricket format |
| `competition` | VARCHAR | Tournament name |
| `gender` | VARCHAR | Male/female |
| `venue` | VARCHAR | Stadium name |
| `city` | VARCHAR | City name |
| `match_date` | DATE | First day of match |
| `team1` | VARCHAR | First team |
| `team2` | VARCHAR | Second team |
| `toss_winner` | VARCHAR | Toss winner |
| `toss_decision` | VARCHAR | Bat or field |
| `match_outcome` | JSON | Result details |

---

### fantasy_points

Fantasy cricket scoring.

| Column | Type | Description |
|--------|------|-------------|
| `player` | VARCHAR | Player name |
| `team` | VARCHAR | Team name |
| `match_type` | VARCHAR | Cricket format |
| `competition` | VARCHAR | Tournament name |
| `gender` | VARCHAR | Male/female |
| `batting_points` | BIGINT | Points from batting |
| `four_points` | BIGINT | Points from fours |
| `six_points` | BIGINT | Points from sixes |
| `milestone_bonus` | INTEGER | 30/50/100 bonuses |
| `dismissal_penalty` | BIGINT | Points lost from dismissals |
| `total_fantasy_points` | BIGINT | Total fantasy score |

---

## Common Query Patterns

### Join matches with innings

```sql
SELECT m.match_type, i.team, i.inning_number
FROM matches m
JOIN innings i ON m.match_id = i.match_id
WHERE m.competition = 'IPL';
```

### Join innings with deliveries

```sql
SELECT i.team, d.batsman, SUM(d.runs_batsman) as runs
FROM innings i
JOIN deliveries d ON i.inning_id = d.inning_id
GROUP BY i.team, d.batsman;
```

### Link players to registry

```sql
SELECT p.name, pr.unique_name, pr.key_cricinfo
FROM players p
LEFT JOIN player_registry pr ON p.registry_identifier = pr.identifier
WHERE pr.key_cricinfo IS NOT NULL;
```

---

## See Also

- [Working with Views](../user-guide/views.md)
- [Querying Data](../user-guide/querying-data.md)
- [Player Registry](../advanced/player-registry.md)
