import duckdb
import yaml
import os
from typing import Optional, List
from pathlib import Path


class CricketDB:
    """A DuckDB-based cricket data warehouse for Cricsheet YAML files."""
    
    def __init__(self, db_path: str = "cricket.duckdb"):
        """Initialize the CricketDB with a DuckDB connection."""
        self.db_path = db_path
        self.conn = duckdb.connect(db_path)
        self._initialize_schema()
    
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
                role VARCHAR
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
    
    def parse_yaml_file(self, file_path: str) -> dict:
        """Parse a Cricsheet YAML file."""
        with open(file_path, 'r') as file:
            return yaml.safe_load(file)
    
    def ingest_match(self, data: dict, match_id: str):
        """Ingest a single match into the database."""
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
                
                delivery_id = f"{inning_id}_{over}_{ball}"
                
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
        """Ingest all YAML files in a directory."""
        path = Path(directory_path)
        for file_path in path.glob("*.yaml"):
            match_id = file_path.stem
            data = self.parse_yaml_file(str(file_path))
            self.ingest_match(data, match_id)
            print(f"Ingested match {match_id}")
    
    def query(self, sql: str):
        """Execute a SQL query against the database."""
        return self.conn.execute(sql).fetchall()
    
    def close(self):
        """Close the database connection."""
        self.conn.close()