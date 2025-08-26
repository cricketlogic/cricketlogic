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
        
        # Test ingestion
        db.ingest_directory(data_dir)
        
        # Test querying
        matches = db.query("SELECT COUNT(*) FROM matches")
        assert matches[0][0] == 1, f"Expected 1 match, got {matches[0][0]}"
        
        innings = db.query("SELECT COUNT(*) FROM innings")
        assert innings[0][0] == 2, f"Expected 2 innings, got {innings[0][0]}"
        
        deliveries = db.query("SELECT COUNT(*) FROM deliveries")
        assert deliveries[0][0] == 3, f"Expected 3 deliveries, got {deliveries[0][0]}"
        
        # Test specific queries
        match_data = db.query("SELECT match_type, city, venue FROM matches")
        assert match_data[0][0] == "Test", f"Expected match_type 'Test', got {match_data[0][0]}"
        assert match_data[0][1] == "London", f"Expected city 'London', got {match_data[0][1]}"
        
        db.close()
        
    print("Data ingestion test passed!")

if __name__ == "__main__":
    test_data_ingestion()