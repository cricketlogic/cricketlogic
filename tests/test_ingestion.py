import os
import tempfile
from cricketlogic import CricketDB

def test_data_ingestion():
    # Create a temporary directory for our test
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create database
        db_path = os.path.join(temp_dir, "test.db")
        db = CricketDB(db_path)
        
        # Create sample data directory
        data_dir = os.path.join(temp_dir, "data")
        os.makedirs(data_dir, exist_ok=True)
        
        # Create a sample YAML file
        yaml_content = """
meta:
  data_version: 0.9
  created: 2023-07-22
  revision: 2
info:
  balls_per_over: 6
  city: London
  competition: Test Match
  dates:
  - 2023-07-20
  gender: male
  match_type: Test
  match_type_number: 1234
  neutral_venue: false
  teams:
  - England
  - Australia
  players:
    England:
    - Rory Burns
    - Dom Sibley
    Australia:
    - David Warner
    - Marcus Harris
  toss:
    decision: bat
    winner: England
  venue: Lord's Cricket Ground
  outcome:
    winner: England
    by:
      runs: 123
innings:
- 1st innings:
    team: England
    deliveries:
    - 0.1:
        batsman: Rory Burns
        bowler: Pat Cummins
        non_striker: Dom Sibley
        runs:
          batsman: 0
          extras: 0
          total: 0
    - 0.2:
        batsman: Rory Burns
        bowler: Pat Cummins
        non_striker: Dom Sibley
        runs:
          batsman: 1
          extras: 0
          total: 1
- 2nd innings:
    team: Australia
    deliveries:
    - 0.1:
        batsman: David Warner
        bowler: James Anderson
        non_striker: Marcus Harris
        runs:
          batsman: 0
          extras: 0
          total: 0
        """
        
        yaml_file = os.path.join(data_dir, "test_match.yaml")
        with open(yaml_file, "w") as f:
            f.write(yaml_content)

        # Nested directory with .yml extension
        nested_dir = os.path.join(data_dir, "nested")
        os.makedirs(nested_dir, exist_ok=True)
        yaml_content_nested = """
meta:
  data_version: 1.0
  created: 2023-08-15
  revision: 1
  match_id: nested_match
info:
  balls_per_over: 6
  city: Mumbai
  competition: ODI Series
  dates:
  - 2023-08-14
  gender: male
  match_type: ODI
  match_type_number: 5678
  neutral_venue: false
  teams:
  - India
  - Pakistan
  players:
    India:
    - Rohit Sharma
    - Virat Kohli
    Pakistan:
    - Babar Azam
    - Shaheen Afridi
  toss:
    decision: field
    winner: Pakistan
  venue: Wankhede Stadium
  outcome:
    winner: India
    by:
      runs: 25
innings:
- 1st innings:
    team: India
    deliveries:
    - 0.1:
        batsman: Rohit Sharma
        bowler: Shaheen Afridi
        non_striker: Virat Kohli
        runs:
          batsman: 4
          extras: 0
          total: 4
    - 0.2:
        batsman: Rohit Sharma
        bowler: Shaheen Afridi
        non_striker: Virat Kohli
        runs:
          batsman: 0
          extras: 1
          total: 1
- 2nd innings:
    team: Pakistan
    deliveries:
    - 0.1:
        batsman: Babar Azam
        bowler: Jasprit Bumrah
        non_striker: Mohammad Rizwan
        runs:
          batsman: 1
          extras: 0
          total: 1
        """
        nested_file = os.path.join(nested_dir, "second_match.yml")
        with open(nested_file, "w") as f:
            f.write(yaml_content_nested)
        
        # Test ingestion
        db.ingest_directory(data_dir)
        
        # Test querying
        matches = db.query("SELECT COUNT(*) FROM matches")
        assert matches[0][0] == 2, f"Expected 2 matches, got {matches[0][0]}"
        
        innings = db.query("SELECT COUNT(*) FROM innings")
        assert innings[0][0] == 4, f"Expected 4 innings, got {innings[0][0]}"
        
        deliveries = db.query("SELECT COUNT(*) FROM deliveries")
        assert deliveries[0][0] == 6, f"Expected 6 deliveries, got {deliveries[0][0]}"
        
        teams_count = db.query("SELECT COUNT(*) FROM teams")
        assert teams_count[0][0] == 4, f"Expected 4 teams, got {teams_count[0][0]}"
        
        players = db.query("SELECT COUNT(*) FROM players")
        assert players[0][0] == 8, f"Expected 8 players, got {players[0][0]}"
        
        # Test specific queries
        match_data = db.query("SELECT match_type, city, venue FROM matches ORDER BY match_type")
        assert match_data[0][0] == "ODI", f"Expected first match_type 'ODI', got {match_data[0][0]}"
        assert match_data[1][1] == "London", f"Expected city 'London', got {match_data[1][1]}"
        
        db.close()
        
    print("Data ingestion test passed!")

if __name__ == "__main__":
    test_data_ingestion()
