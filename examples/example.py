#!/usr/bin/env python3
"""
Example script demonstrating how to use CricketLogic.
"""

from cricketlogic import CricketDB
import tempfile
import os

def main():
    # Create a temporary directory for our example
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create database
        db_path = os.path.join(temp_dir, "example.db")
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
        
        yaml_file = os.path.join(data_dir, "example_match.yaml")
        with open(yaml_file, "w") as f:
            f.write(yaml_content)
        
        # Ingest the data
        print("Ingesting sample data...")
        db.ingest_directory(data_dir)
        
        # Query the data
        print("\nQuerying matches table:")
        matches = db.query("SELECT match_type, city, venue FROM matches")
        for match in matches:
            print(f"  Match Type: {match[0]}, City: {match[1]}, Venue: {match[2]}")
        
        print("\nQuerying innings table:")
        innings = db.query("SELECT team, declared, forfeited FROM innings")
        for inning in innings:
            print(f"  Team: {inning[0]}, Declared: {inning[1]}, Forfeited: {inning[2]}")
        
        print("\nQuerying deliveries table:")
        deliveries = db.query("SELECT batsman, bowler, runs_total FROM deliveries")
        for delivery in deliveries:
            print(f"  Batsman: {delivery[0]}, Bowler: {delivery[1]}, Runs: {delivery[2]}")
        
        # Close the database
        db.close()
        
        print(f"\nExample completed. Database created at: {db_path}")

if __name__ == "__main__":
    main()