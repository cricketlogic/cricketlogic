#!/usr/bin/env python3
"""
Integration test demonstrating the full workflow.
"""

import requests
import time
import subprocess
import os
import tempfile

def main():
    API_TOKEN = "integration-test-token"
    headers = {"Authorization": f"Bearer {API_TOKEN}"}

    # Create a temporary directory for our test
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create database path
        db_path = os.path.join(temp_dir, "integration_test.db")
        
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
        
        yaml_file = os.path.join(data_dir, "integration_test_match.yaml")
        with open(yaml_file, "w") as f:
            f.write(yaml_content)
        
        # Initialize the database
        from cricketlogic import CricketDB
        db = CricketDB(db_path)
        db.close()
        
        # Start the web service
        print("Starting web service...")
        process = subprocess.Popen([
            "uv", "run", "cricketlogic", "serve",
            "--host", "127.0.0.1",
            "--port", "8002",
            "--db-path", db_path,
            "--api-token", API_TOKEN
        ])
        
        # Wait for the service to start
        time.sleep(3)
        
        try:
            # Test health endpoint
            print("Testing health endpoint...")
            response = requests.get("http://127.0.0.1:8002/health")
            assert response.status_code == 200
            assert response.json()["status"] == "ok"
            print("  Health check passed!")
            
            # Test tables endpoint
            print("Testing tables endpoint...")
            response = requests.get("http://127.0.0.1:8002/tables", headers=headers)
            assert response.status_code == 200
            tables = response.json()["tables"]
            expected_tables = {"matches", "innings", "deliveries", "players", "teams"}
            assert expected_tables.issubset(set(tables))
            print("  Tables endpoint passed!")
            
            # Ingest data using CLI
            print("Ingesting data...")
            ingest_process = subprocess.run([
                "uv", "run", "cricketlogic", "ingest",
                data_dir,
                "--db-path", db_path
            ], capture_output=True, text=True)
            
            assert ingest_process.returncode == 0
            print("  Data ingestion completed!")
            
            # Query data through web API
            print("Querying data through web API...")
            response = requests.post(
                "http://127.0.0.1:8002/query",
                headers=headers,
                json={"sql": "SELECT COUNT(*) AS match_count FROM matches"}
            )
            assert response.status_code == 200
            body = response.json()
            results = body["results"]
            assert len(results) == 1
            assert results[0].get("match_count") == 1
            print("  Query through web API passed!")
            
            print("\nAll integration tests passed!")
            
        finally:
            # Terminate the web service
            print("Stopping web service...")
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()

if __name__ == "__main__":
    main()
