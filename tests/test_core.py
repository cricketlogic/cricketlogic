import os
import tempfile
from cricketlogic import CricketDB

def test_cricket_db():
    # Create a temporary database for testing
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = os.path.join(temp_dir, "test.db")
        db = CricketDB(db_path)
        
        # Test that we can create tables
        tables = db.query("SHOW TABLES")
        expected_tables = {'matches', 'innings', 'deliveries', 'players', 'teams'}
        actual_tables = {row[0] for row in tables}
        
        assert expected_tables.issubset(actual_tables), f"Missing tables: {expected_tables - actual_tables}"
        
        # Test that we can close the database
        db.close()
        
        # Test that we can reopen the database
        db2 = CricketDB(db_path)
        tables2 = db2.query("SHOW TABLES")
        actual_tables2 = {row[0] for row in tables2}
        
        assert expected_tables.issubset(actual_tables2), f"Missing tables after reopening: {expected_tables - actual_tables2}"
        
        db2.close()
        
    print("All tests passed!")

if __name__ == "__main__":
    test_cricket_db()