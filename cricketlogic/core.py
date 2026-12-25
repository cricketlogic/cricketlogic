import duckdb
import yaml
import re
from typing import List, Dict, Any
from pathlib import Path


class CricketDB:
    """A DuckDB-based cricket data warehouse for Cricsheet YAML files."""

    _IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
    
    def __init__(self, db_path: str = "cricket.duckdb"):
        """Initialize the CricketDB with a DuckDB connection."""
        self.db_path = db_path
        self.conn = duckdb.connect(db_path)
        self._initialize_schema()
        self._create_predefined_views()
    
    def _initialize_schema(self):
        """Create the necessary tables for the cricket data warehouse."""
        # Matches table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS matches (
                match_id VARCHAR PRIMARY KEY,
                data_version VARCHAR,
                created DATE,
                revision INTEGER,
                balls_per_over INTEGER,
                city VARCHAR,
                competition VARCHAR,
                dates DATE[],
                gender VARCHAR,
                match_type VARCHAR,
                match_type_number INTEGER,
                neutral_venue BOOLEAN,
                overs INTEGER,
                player_of_match VARCHAR[],
                teams VARCHAR[],
                toss_decision VARCHAR,
                toss_winner VARCHAR,
                toss_uncontested BOOLEAN,
                venue VARCHAR,
                outcome JSON
            )
        """)
        
        # Innings table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS innings (
                inning_id VARCHAR PRIMARY KEY,
                match_id VARCHAR,
                inning_number INTEGER,
                team VARCHAR,
                absent_hurt JSON,
                penalty_runs_pre INTEGER,
                penalty_runs_post INTEGER,
                declared BOOLEAN,
                forfeited BOOLEAN
            )
        """)
        
        # Deliveries table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS deliveries (
                delivery_id VARCHAR PRIMARY KEY,
                inning_id VARCHAR,
                over_number INTEGER,
                ball_number INTEGER,
                batsman VARCHAR,
                bowler VARCHAR,
                non_striker VARCHAR,
                runs_batsman INTEGER,
                runs_extras INTEGER,
                runs_total INTEGER,
                runs_non_boundary BOOLEAN,
                wicket JSON,
                extras JSON,
                replacements JSON
            )
        """)
        
        # Players table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS players (
                player_id VARCHAR PRIMARY KEY,
                name VARCHAR,
                team VARCHAR,
                role VARCHAR,
                registry_identifier VARCHAR
            )
        """)

        # Player registry table (from cricsheet.org/register)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS player_registry (
                identifier VARCHAR PRIMARY KEY,
                name VARCHAR,
                unique_name VARCHAR,
                key_bcci VARCHAR,
                key_bcci_2 VARCHAR,
                key_bigbash VARCHAR,
                key_cricbuzz VARCHAR,
                key_cricheroes VARCHAR,
                key_crichq VARCHAR,
                key_cricinfo VARCHAR,
                key_cricinfo_2 VARCHAR,
                key_cricinfo_3 VARCHAR,
                key_cricingif VARCHAR,
                key_cricketarchive VARCHAR,
                key_cricketarchive_2 VARCHAR,
                key_cricketworld VARCHAR,
                key_nvplay VARCHAR,
                key_nvplay_2 VARCHAR,
                key_opta VARCHAR,
                key_opta_2 VARCHAR,
                key_pulse VARCHAR,
                key_pulse_2 VARCHAR
            )
        """)

        # Player name variations table (from cricsheet.org/register)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS player_names (
                identifier VARCHAR,
                name VARCHAR,
                PRIMARY KEY (identifier, name),
                FOREIGN KEY (identifier) REFERENCES player_registry(identifier)
            )
        """)

        # Teams table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS teams (
                team_id VARCHAR PRIMARY KEY,
                name VARCHAR,
                country VARCHAR
            )
        """)
    
    def _create_predefined_views(self):
        """Create predefined views for common cricket analytics."""
        # Batting performance view
        self.conn.execute("""
            CREATE OR REPLACE VIEW batting_performance AS
            SELECT 
                d.batsman,
                i.team,
                m.match_type,
                m.competition,
                m.gender,
                COUNT(*) as balls_faced,
                SUM(d.runs_batsman) as runs_scored,
                SUM(CASE WHEN d.wicket IS NOT NULL AND d.wicket->>'kind' != 'run out' THEN 1 ELSE 0 END) as dismissals,
                SUM(CASE WHEN d.runs_total = 4 THEN 1 ELSE 0 END) as fours,
                SUM(CASE WHEN d.runs_total = 6 THEN 1 ELSE 0 END) as sixes,
                CASE 
                    WHEN SUM(CASE WHEN d.wicket IS NOT NULL AND d.wicket->>'kind' != 'run out' THEN 1 ELSE 0 END) = 0 
                    THEN SUM(d.runs_batsman)
                    ELSE SUM(d.runs_batsman) / SUM(CASE WHEN d.wicket IS NOT NULL AND d.wicket->>'kind' != 'run out' THEN 1 ELSE 0 END)
                END as batting_average,
                CASE 
                    WHEN COUNT(*) > 0 
                    THEN (SUM(d.runs_batsman) * 100.0) / COUNT(*)
                    ELSE 0
                END as strike_rate
            FROM deliveries d
            JOIN innings i ON d.inning_id = i.inning_id
            JOIN matches m ON i.match_id = m.match_id
            WHERE d.batsman IS NOT NULL
            GROUP BY d.batsman, i.team, m.match_type, m.competition, m.gender
        """)
        
        # Bowling performance view
        self.conn.execute("""
            CREATE OR REPLACE VIEW bowling_performance AS
            SELECT 
                d.bowler,
                i.team,
                m.match_type,
                m.competition,
                m.gender,
                COUNT(DISTINCT i.inning_id) as innings_bowled,
                COUNT(*) as balls_bowled,
                SUM(d.runs_total) as runs_conceded,
                SUM(CASE WHEN d.wicket IS NOT NULL AND d.wicket->>'kind' IN ('bowled', 'caught', 'lbw', 'stumped', 'hit wicket') THEN 1 ELSE 0 END) as wickets_taken,
                CASE 
                    WHEN SUM(CASE WHEN d.wicket IS NOT NULL AND d.wicket->>'kind' IN ('bowled', 'caught', 'lbw', 'stumped', 'hit wicket') THEN 1 ELSE 0 END) > 0 
                    THEN (SUM(d.runs_total) * 1.0) / SUM(CASE WHEN d.wicket IS NOT NULL AND d.wicket->>'kind' IN ('bowled', 'caught', 'lbw', 'stumped', 'hit wicket') THEN 1 ELSE 0 END)
                    ELSE SUM(d.runs_total) * 1.0
                END as bowling_average,
                CASE 
                    WHEN COUNT(*) > 0 
                    THEN (SUM(d.runs_total) * 6.0) / COUNT(*)
                    ELSE 0
                END as economy_rate,
                CASE 
                    WHEN SUM(CASE WHEN d.wicket IS NOT NULL AND d.wicket->>'kind' IN ('bowled', 'caught', 'lbw', 'stumped', 'hit wicket') THEN 1 ELSE 0 END) > 0 
                    THEN (COUNT(*) * 1.0) / SUM(CASE WHEN d.wicket IS NOT NULL AND d.wicket->>'kind' IN ('bowled', 'caught', 'lbw', 'stumped', 'hit wicket') THEN 1 ELSE 0 END)
                    ELSE COUNT(*) * 1.0
                END as bowling_strike_rate
            FROM deliveries d
            JOIN innings i ON d.inning_id = i.inning_id
            JOIN matches m ON i.match_id = m.match_id
            WHERE d.bowler IS NOT NULL
            GROUP BY d.bowler, i.team, m.match_type, m.competition, m.gender
        """)
        
        # Partnership view
        self.conn.execute("""
            CREATE OR REPLACE VIEW partnerships AS
            SELECT 
                i.team,
                d1.batsman as batsman1,
                d1.non_striker as batsman2,
                m.match_type,
                m.competition,
                m.gender,
                SUM(d1.runs_total) as partnership_runs,
                COUNT(*) as balls_faced,
                SUM(CASE WHEN d1.wicket IS NOT NULL THEN 1 ELSE 0 END) as partnership_wickets
            FROM deliveries d1
            JOIN innings i ON d1.inning_id = i.inning_id
            JOIN matches m ON i.match_id = m.match_id
            WHERE d1.batsman IS NOT NULL AND d1.non_striker IS NOT NULL
            GROUP BY i.team, d1.batsman, d1.non_striker, m.match_type, m.competition, m.gender
        """)
        
        # Match summary view
        self.conn.execute("""
            CREATE OR REPLACE VIEW match_summary AS
            SELECT 
                m.match_id,
                m.match_type,
                m.competition,
                m.gender,
                m.venue,
                m.city,
                m.dates[1] as match_date,
                m.teams[1] as team1,
                m.teams[2] as team2,
                m.toss_winner,
                m.toss_decision,
                m.outcome as match_outcome
            FROM matches m
        """)
        
        # Fantasy points view (basic fantasy cricket scoring)
        self.conn.execute("""
            CREATE OR REPLACE VIEW fantasy_points AS
            SELECT 
                d.batsman as player,
                i.team,
                m.match_type,
                m.competition,
                m.gender,
                SUM(d.runs_batsman) as batting_points,
                SUM(CASE WHEN d.runs_total = 4 THEN 1 ELSE 0 END) as four_points,
                SUM(CASE WHEN d.runs_total = 6 THEN 2 ELSE 0 END) as six_points,
                CASE 
                    WHEN SUM(d.runs_batsman) >= 30 AND SUM(d.runs_batsman) < 50 THEN 4
                    WHEN SUM(d.runs_batsman) >= 50 AND SUM(d.runs_batsman) < 100 THEN 8
                    WHEN SUM(d.runs_batsman) >= 100 THEN 16
                    ELSE 0
                END as milestone_bonus,
                SUM(CASE WHEN d.wicket IS NOT NULL AND d.wicket->>'kind' != 'run out' THEN -2 ELSE 0 END) as dismissal_penalty,
                SUM(d.runs_batsman) + 
                SUM(CASE WHEN d.runs_total = 4 THEN 1 ELSE 0 END) + 
                SUM(CASE WHEN d.runs_total = 6 THEN 2 ELSE 0 END) + 
                CASE 
                    WHEN SUM(d.runs_batsman) >= 30 AND SUM(d.runs_batsman) < 50 THEN 4
                    WHEN SUM(d.runs_batsman) >= 50 AND SUM(d.runs_batsman) < 100 THEN 8
                    WHEN SUM(d.runs_batsman) >= 100 THEN 16
                    ELSE 0
                END + 
                SUM(CASE WHEN d.wicket IS NOT NULL AND d.wicket->>'kind' != 'run out' THEN -2 ELSE 0 END) as total_fantasy_points
            FROM deliveries d
            JOIN innings i ON d.inning_id = i.inning_id
            JOIN matches m ON i.match_id = m.match_id
            WHERE d.batsman IS NOT NULL
            GROUP BY d.batsman, i.team, m.match_type, m.competition, m.gender
            
            UNION ALL
            
            SELECT 
                d.bowler as player,
                i.team,
                m.match_type,
                m.competition,
                m.gender,
                0 as batting_points,
                0 as four_points,
                0 as six_points,
                0 as milestone_bonus,
                SUM(CASE WHEN d.wicket IS NOT NULL AND d.wicket->>'kind' IN ('bowled', 'caught', 'lbw', 'stumped', 'hit wicket') THEN 25 ELSE 0 END) as wicket_points,
                SUM(CASE WHEN d.wicket IS NOT NULL AND d.wicket->>'kind' IN ('bowled', 'caught', 'lbw', 'stumped', 'hit wicket') THEN 25 ELSE 0 END) as total_fantasy_points
            FROM deliveries d
            JOIN innings i ON d.inning_id = i.inning_id
            JOIN matches m ON i.match_id = m.match_id
            WHERE d.bowler IS NOT NULL
            GROUP BY d.bowler, i.team, m.match_type, m.competition, m.gender
        """)
    
    def quote_identifier(self, name: str, identifier_type: str = "identifier") -> str:
        """Validate and quote an identifier for safe SQL usage."""
        if not self._IDENTIFIER_PATTERN.match(name):
            raise ValueError(f"Invalid {identifier_type} name: {name}")
        return f'"{name}"'
    
    def create_custom_view(self, view_name: str, sql_query: str):
        """Create a custom view in the database."""
        quoted_name = self.quote_identifier(view_name, "view")
        self.conn.execute(f"CREATE OR REPLACE VIEW {quoted_name} AS {sql_query}")
    
    def list_views(self) -> List[str]:
        """List all views in the database."""
        result = self.conn.execute("SELECT table_name FROM information_schema.tables WHERE table_type = 'VIEW'").fetchall()
        return [row[0] for row in result]
    
    def get_view_definition(self, view_name: str) -> str:
        """Get the SQL definition of a view."""
        self.quote_identifier(view_name, "view")
        result = self.conn.execute("SELECT sql FROM duckdb_views WHERE view_name = ?", [view_name]).fetchone()
        return result[0] if result else ""
    
    def get_tables(self) -> List[str]:
        """Return a list of all table names."""
        tables = self.conn.execute("SHOW TABLES").fetchall()
        return [row[0] for row in tables]
    
    def describe_table(self, table_name: str) -> List[Dict[str, Any]]:
        """Describe a table's schema."""
        quoted = self.quote_identifier(table_name, "table")
        rows = self.conn.execute(f"DESCRIBE {quoted}").fetchall()
        columns = []
        for row in rows:
            columns.append({
                "name": row[0],
                "type": row[1],
                "null": row[2],
                "key": row[3],
                "default": row[4],
                "extra": row[5]
            })
        return columns
    
    def match_exists(self, match_id: str) -> bool:
        """Check if a match with the given ID already exists in the database."""
        result = self.conn.execute("SELECT COUNT(*) FROM matches WHERE match_id = ?", [match_id]).fetchone()
        return result[0] > 0 if result else False
    
    def parse_yaml_file(self, file_path: str) -> dict:
        """Parse a Cricsheet YAML file."""
        with open(file_path, 'r') as file:
            return yaml.safe_load(file)
    
    def ingest_match(self, data: dict, match_id: str):
        """Ingest a single match into the database."""
        # Check if match already exists
        if self.match_exists(match_id):
            print(f"Match {match_id} already exists in database. Skipping.")
            return
        
        # Insert match data
        match_data = {
            'match_id': match_id,
            'data_version': data['meta'].get('data_version'),
            'created': data['meta'].get('created'),
            'revision': data['meta'].get('revision'),
            'balls_per_over': data['info'].get('balls_per_over'),
            'city': data['info'].get('city'),
            'competition': data['info'].get('competition'),
            'dates': data['info'].get('dates'),
            'gender': data['info'].get('gender'),
            'match_type': data['info'].get('match_type'),
            'match_type_number': data['info'].get('match_type_number'),
            'neutral_venue': data['info'].get('neutral_venue'),
            'overs': data['info'].get('overs'),
            'player_of_match': data['info'].get('player_of_match'),
            'teams': data['info'].get('teams'),
            'toss_decision': data['info']['toss'].get('decision'),
            'toss_winner': data['info']['toss'].get('winner'),
            'toss_uncontested': data['info']['toss'].get('uncontested'),
            'venue': data['info'].get('venue'),
            'outcome': data['info'].get('outcome')
        }
        
        self.conn.execute("""
            INSERT OR REPLACE INTO matches VALUES (
                $match_id, $data_version, $created, $revision, $balls_per_over,
                $city, $competition, $dates, $gender, $match_type,
                $match_type_number, $neutral_venue, $overs, $player_of_match,
                $teams, $toss_decision, $toss_winner, $toss_uncontested, $venue, $outcome
            )
        """, match_data)

        # Insert team data
        teams = data['info'].get('teams', [])
        for team in teams:
            team_record = {
                'team_id': team,
                'name': team,
                'country': data['info'].get('country')
            }
            self.conn.execute("""
                INSERT OR IGNORE INTO teams VALUES (
                    $team_id, $name, $country
                )
            """, team_record)

        # Insert player data if available
        players = data['info'].get('players', {})
        for team_name, player_list in players.items():
            for player_name in player_list:
                player_record = {
                    'player_id': f"{team_name}_{player_name}",
                    'name': player_name,
                    'team': team_name,
                    'role': None,
                    'registry_identifier': None
                }
                self.conn.execute("""
                    INSERT OR IGNORE INTO players VALUES (
                        $player_id, $name, $team, $role, $registry_identifier
                    )
                """, player_record)
        
        # Insert innings and deliveries data
        for inning_idx, inning_data in enumerate(data['innings']):
            inning_key = list(inning_data.keys())[0]
            inning_id = f"{match_id}_{inning_idx}"
            
            inning_info = inning_data[inning_key]
            
            inning_record = {
                'inning_id': inning_id,
                'match_id': match_id,
                'inning_number': inning_idx + 1,
                'team': inning_info.get('team'),
                'absent_hurt': inning_info.get('absent_hurt'),
                'penalty_runs_pre': inning_info.get('penalty_runs', {}).get('pre'),
                'penalty_runs_post': inning_info.get('penalty_runs', {}).get('post'),
                'declared': 'declared' in inning_info,
                'forfeited': 'forfeited' in inning_info
            }
            
            self.conn.execute("""
                INSERT OR REPLACE INTO innings VALUES (
                    $inning_id, $match_id, $inning_number, $team, $absent_hurt,
                    $penalty_runs_pre, $penalty_runs_post, $declared, $forfeited
                )
            """, inning_record)
            
            # Insert deliveries
            for delivery_idx, delivery_data in enumerate(inning_info.get('deliveries', [])):
                key = list(delivery_data.keys())[0]
                if isinstance(key, float):
                    over = int(key)
                    ball = int((key - over) * 10)
                else:
                    over, ball = map(int, str(key).split('.'))
                
                delivery_info = delivery_data[key]
                
                delivery_id = f"{inning_id}_{delivery_idx}"
                
                delivery_record = {
                    'delivery_id': delivery_id,
                    'inning_id': inning_id,
                    'over_number': over,
                    'ball_number': ball,
                    'batsman': delivery_info.get('batsman'),
                    'bowler': delivery_info.get('bowler'),
                    'non_striker': delivery_info.get('non_striker'),
                    'runs_batsman': delivery_info['runs'].get('batsman', 0),
                    'runs_extras': delivery_info['runs'].get('extras', 0),
                    'runs_total': delivery_info['runs'].get('total', 0),
                    'runs_non_boundary': delivery_info['runs'].get('non_boundary', False),
                    'wicket': delivery_info.get('wicket'),
                    'extras': delivery_info.get('extras'),
                    'replacements': delivery_info.get('replacements')
                }
                
                self.conn.execute("""
                    INSERT OR REPLACE INTO deliveries VALUES (
                        $delivery_id, $inning_id, $over_number, $ball_number, $batsman,
                        $bowler, $non_striker, $runs_batsman, $runs_extras, $runs_total,
                        $runs_non_boundary, $wicket, $extras, $replacements
                    )
                """, delivery_record)
    
    def ingest_directory(self, directory_path: str):
        """Ingest all YAML/YML files recursively in a directory."""
        path = Path(directory_path)
        if not path.exists():
            raise FileNotFoundError(f"Directory {directory_path} does not exist")
        
        candidates = []
        if path.is_file():
            candidates = [path]
        else:
            for file_path in path.rglob("*"):
                if file_path.is_file() and file_path.suffix.lower() in {".yaml", ".yml"}:
                    candidates.append(file_path)
        
        if not candidates:
            print(f"No YAML files found in {directory_path}")
            return
        
        for file_path in sorted(candidates):
            try:
                data = self.parse_yaml_file(str(file_path))
                match_id = data.get('meta', {}).get('match_id') or file_path.stem
                self.ingest_match(data, match_id)
                print(f"Ingested match {match_id} from {file_path}")
            except Exception as exc:
                print(f"Failed to ingest {file_path}: {exc}")
    
    def query(self, sql: str):
        """Execute a SQL query against the database."""
        return self.conn.execute(sql).fetchall()
    
    def get_warehouse_schema(self) -> Dict[str, List[str]]:
        """Get the schema of the data warehouse for use by agents."""
        schema = {}
        
        # Get table schemas
        tables = self.query("SHOW TABLES")
        for table_row in tables:
            table_name = table_row[0]
            columns = self.query(f"DESCRIBE {table_name}")
            schema[table_name] = [col[0] for col in columns]  # Column names
        
        # Get view definitions
        views = self.list_views()
        schema["views"] = views
        
        return schema
    
    def ingest_player_registry(self, people_csv_path: str, names_csv_path: str):
        """
        Ingest player registry data from cricsheet.org CSV files.

        Args:
            people_csv_path: Path to people.csv file
            names_csv_path: Path to names.csv file
        """
        import csv

        # Ingest people.csv
        print(f"Ingesting player registry from {people_csv_path}...")
        with open(people_csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                # Convert empty strings to None for optional fields
                for key in row:
                    if row[key] == '':
                        row[key] = None

                self.conn.execute("""
                    INSERT OR REPLACE INTO player_registry VALUES (
                        $identifier, $name, $unique_name,
                        $key_bcci, $key_bcci_2, $key_bigbash, $key_cricbuzz,
                        $key_cricheroes, $key_crichq, $key_cricinfo,
                        $key_cricinfo_2, $key_cricinfo_3, $key_cricingif,
                        $key_cricketarchive, $key_cricketarchive_2,
                        $key_cricketworld, $key_nvplay, $key_nvplay_2,
                        $key_opta, $key_opta_2, $key_pulse, $key_pulse_2
                    )
                """, row)
                count += 1

            print(f"Ingested {count} players from registry")

        # Ingest names.csv
        print(f"Ingesting player name variations from {names_csv_path}...")
        with open(names_csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            count = 0
            for row in reader:
                self.conn.execute("""
                    INSERT OR REPLACE INTO player_names VALUES (
                        $identifier, $name
                    )
                """, row)
                count += 1

            print(f"Ingested {count} name variations")

        # Update players table with registry identifiers where possible
        self._link_players_to_registry()

    def _link_players_to_registry(self):
        """
        Link existing players to registry identifiers by matching names.

        This matches player names against the registry's unique_name field
        and name variations.
        """
        print("Linking players to registry...")

        # Try exact match on unique_name first
        self.conn.execute("""
            UPDATE players
            SET registry_identifier = (
                SELECT identifier
                FROM player_registry
                WHERE player_registry.unique_name = players.name
                LIMIT 1
            )
            WHERE registry_identifier IS NULL
        """)

        # Try match on name variations
        self.conn.execute("""
            UPDATE players
            SET registry_identifier = (
                SELECT identifier
                FROM player_names
                WHERE player_names.name = players.name
                LIMIT 1
            )
            WHERE registry_identifier IS NULL
        """)

        matched = self.conn.execute("""
            SELECT COUNT(*) FROM players WHERE registry_identifier IS NOT NULL
        """).fetchone()[0]

        total = self.conn.execute("SELECT COUNT(*) FROM players").fetchone()[0]

        print(f"Matched {matched}/{total} players to registry")

    def get_warehouse_info(self) -> str:
        """Get detailed information about the data warehouse for use by agents."""
        info = []
        info.append("Cricket Data Warehouse Schema:")
        info.append("==============================")

        # Get table information
        tables = self.query("SHOW TABLES")
        for table_row in tables:
            table_name = table_row[0]
            info.append(f"\nTable: {table_name}")
            columns = self.query(f"DESCRIBE {table_name}")
            for col in columns:
                info.append(f"  - {col[0]} ({col[1]})")
        
        # Get view information
        info.append("\nPredefined Views:")
        info.append("=================")
        views = self.list_views()
        for view_name in views:
            info.append(f"\nView: {view_name}")
            # Get a sample of the view data to show structure
            try:
                sample_data = self.query(f"SELECT * FROM {view_name} LIMIT 1")
                if sample_data:
                    columns = self.query(f"DESCRIBE {view_name}")
                    for col in columns:
                        info.append(f"  - {col[0]} ({col[1]})")
            except Exception:
                info.append("  - (Unable to describe view structure)")
        
        # Add important filtering information
        info.append("\nImportant Filtering Information:")
        info.append("================================")
        info.append("For nearly all aggregate queries, you should consider filtering by:")
        info.append("  - match_type (e.g., 'Test', 'ODI', 'T20')")
        info.append("  - competition (e.g., 'ICC World Cup', 'The Ashes')")
        info.append("  - gender (e.g., 'male', 'female')")
        info.append("\nUnique match identifier: match_id (filename of the ingested YAML file)")
        
        return "\n".join(info)
    
    def disable_external_access(self):
        """Stop this connection from reading local files or URLs and loading extensions.

        Use before running SQL that comes from a user or a model. The setting
        applies to the database instance while this connection is open, and
        DuckDB does not allow switching it back on.
        """
        self.conn.execute("SET enable_external_access = false")

    def close(self):
        """Close the database connection."""
        self.conn.close()
