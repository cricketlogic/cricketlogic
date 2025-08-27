#!/usr/bin/env python3
"""
Test script for the views functionality.
"""

from cricketlogic import CricketDB
import tempfile
import os

def test_views():
    # Create a temporary directory for our test
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create database
        db_path = os.path.join(temp_dir, "views_test.db")
        db = CricketDB(db_path)
        
        # Test listing views
        views = db.list_views()
        expected_views = {"batting_performance", "bowling_performance", "partnerships", "match_summary", "fantasy_points"}
        assert expected_views.issubset(set(views)), f"Missing views: {expected_views - set(views)}"
        print("✓ Predefined views created successfully")
        
        # Test getting view definitions
        for view_name in ["batting_performance", "bowling_performance"]:
            definition = db.get_view_definition(view_name)
            assert definition is not None, f"Could not get definition for view {view_name}"
            assert "SELECT" in definition.upper(), f"View definition for {view_name} doesn't look like SQL"
        print("✓ View definitions accessible")
        
        # Test creating custom view
        db.create_custom_view("test_view", "SELECT * FROM matches")
        views = db.list_views()
        assert "test_view" in views, "Custom view not found in view list"
        print("✓ Custom view creation works")
        
        # Test getting custom view definition
        definition = db.get_view_definition("test_view")
        assert definition is not None, "Could not get definition for custom view"
        assert "SELECT" in definition.upper(), "Custom view definition doesn't look like SQL"
        print("✓ Custom view definition accessible")
        
        # Close the database
        db.close()
        
        print("\nAll views tests passed!")

if __name__ == "__main__":
    test_views()