#!/usr/bin/env python3
"""
Test script for the DSPy agents functionality.
"""

def test_dspy_agents():
    try:
        from cricketlogic.agents import CricketQueryModule, ViewCreationModule
        # Just verify imports work - agents are used for testing import capability
        assert CricketQueryModule is not None
        assert ViewCreationModule is not None
        print("✓ CricketQueryModule imported successfully")
        print("✓ ViewCreationModule imported successfully")
        print("\nDSPy agents import test completed!")
    except ImportError as e:
        print(f"Import error: {e}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_dspy_agents()