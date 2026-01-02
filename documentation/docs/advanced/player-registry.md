# Player Registry

CricketLogic integrates with the [Cricsheet Player Registry](https://cricsheet.org/register/) for accurate player identification.

## Overview

The player registry provides:

- **17,550+ players** with unique identifiers
- **8,766+ name variations** for accurate matching
- **12 external data sources** (ESPNcricinfo, CricketArchive, BCCI, etc.)
- **Automatic name matching** to link match data to registry

## Downloading the Registry

```bash
# Download and ingest player registry
uv run cricketlogic download registry
```

This command:

1. Downloads `people.csv` and `names.csv` from Cricsheet
2. Ingests data into `player_registry` and `player_names` tables
3. Links existing players to registry identifiers

## Database Tables

### player_registry

Main registry with player identifiers and external keys.

| Column | Description |
|--------|-------------|
| `identifier` | Unique Cricsheet identifier (primary key) |
| `name` | Primary player name |
| `unique_name` | Disambiguated unique name |
| `key_cricinfo` | ESPNcricinfo player ID |
| `key_cricketarchive` | CricketArchive player ID |
| `key_bcci` | BCCI player ID |
| `key_bigbash` | Big Bash League ID |
| `key_cricbuzz` | Cricbuzz player ID |
| `key_cricheroes` | Cricheroes ID |
| `key_crichq` | CricHQ ID |
| `key_cricingif` | Cricingif ID |
| `key_cricketworld` | Cricket World ID |
| `key_nvplay` | NVPlay ID |
| `key_opta` | Opta ID |
| `key_pulse` | Pulse ID |

### player_names

Name variations for each player.

| Column | Description |
|--------|-------------|
| `identifier` | Foreign key to player_registry |
| `name` | Name variation |

## Usage Examples

### Find Player by Name

```sql
-- Search for a player by name variation
SELECT pr.identifier, pr.unique_name, pr.key_cricinfo
FROM player_names pn
JOIN player_registry pr ON pn.identifier = pr.identifier
WHERE pn.name LIKE '%Kohli%';
```

### Get ESPNcricinfo Links

```sql
-- Get ESPNcricinfo profile URLs for batsmen
SELECT
    bp.batsman,
    pr.unique_name,
    CONCAT('https://www.espncricinfo.com/player/', pr.key_cricinfo) as cricinfo_url
FROM batting_performance bp
JOIN players p ON bp.batsman = p.name
JOIN player_registry pr ON p.registry_identifier = pr.identifier
WHERE pr.key_cricinfo IS NOT NULL
GROUP BY bp.batsman, pr.unique_name, pr.key_cricinfo
LIMIT 10;
```

### Match Statistics with Registry Data

```sql
-- Get match counts with registry information
SELECT
    p.name,
    pr.unique_name,
    pr.key_cricinfo,
    COUNT(DISTINCT i.match_id) as matches_played
FROM players p
LEFT JOIN player_registry pr ON p.registry_identifier = pr.identifier
JOIN innings i ON p.team = i.team
GROUP BY p.name, pr.unique_name, pr.key_cricinfo
ORDER BY matches_played DESC
LIMIT 20;
```

### Find Unmatched Players

```sql
-- Players not linked to registry
SELECT name, team
FROM players
WHERE registry_identifier IS NULL
GROUP BY name, team;
```

## Python API

### Ingest Registry Manually

```python
from cricketlogic import CricketDB

db = CricketDB()

# Download files first, then ingest
db.ingest_player_registry(
    people_csv_path="/path/to/people.csv",
    names_csv_path="/path/to/names.csv"
)

db.close()
```

### Query Registry Data

```python
from cricketlogic import CricketDB

db = CricketDB()

# Find player in registry
results = db.query("""
    SELECT identifier, unique_name, key_cricinfo
    FROM player_registry
    WHERE unique_name LIKE '%Tendulkar%'
""")

for row in results:
    print(f"ID: {row[0]}, Name: {row[1]}, Cricinfo: {row[2]}")

db.close()
```

## Matching Statistics

After ingestion, CricketLogic reports matching statistics:

```
Registry Statistics:
  Players in registry: 17550
  Name variations: 8766
  Matched players: 12340/15230 (81%)
```

### Improving Match Rates

If match rates are low:

1. **Update registry**: `uv run cricketlogic download registry`
2. **Check name formats**: Ensure names match registry formats
3. **Manual linking**: Update `registry_identifier` in players table

## External Data Sources

The registry includes IDs for these platforms:

| Source | Column | Website |
|--------|--------|---------|
| ESPNcricinfo | `key_cricinfo` | espncricinfo.com |
| CricketArchive | `key_cricketarchive` | cricketarchive.com |
| BCCI | `key_bcci` | bcci.tv |
| Big Bash | `key_bigbash` | bigbash.com.au |
| Cricbuzz | `key_cricbuzz` | cricbuzz.com |
| Cricheroes | `key_cricheroes` | cricheroes.com |
| CricHQ | `key_crichq` | crichq.com |
| Opta | `key_opta` | statsperform.com |
| Pulse | `key_pulse` | - |

## Best Practices

1. **Update regularly**: Run `download registry` weekly
2. **Use unique_name**: For display, use `unique_name` to avoid ambiguity
3. **Link to external sources**: Use `key_cricinfo` for comprehensive player profiles
4. **Handle missing data**: Always use LEFT JOIN when combining with registry

## See Also

- [Data Model](../reference/data-model.md)
- [Downloading Data](../user-guide/downloading-data.md)
