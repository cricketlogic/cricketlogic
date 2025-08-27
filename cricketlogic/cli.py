import argparse
import sys
from cricketlogic.core import CricketDB

def main():
    parser = argparse.ArgumentParser(description="CricketLogic - DuckDB-based cricket data warehouse")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Ingest command
    ingest_parser = subparsers.add_parser("ingest", help="Ingest Cricsheet YAML files into the DuckDB database")
    ingest_parser.add_argument("directory", help="Directory containing Cricsheet YAML files")
    ingest_parser.add_argument("--db-path", default="cricket.duckdb", help="Path to DuckDB database file")
    
    # Query command
    query_parser = subparsers.add_parser("query", help="Execute a SQL query against the cricket database")
    query_parser.add_argument("sql", help="SQL query to execute")
    query_parser.add_argument("--db-path", default="cricket.duckdb", help="Path to DuckDB database file")
    
    # Natural language query command
    nl_query_parser = subparsers.add_parser("ask", help="Ask a natural language question about the cricket data")
    nl_query_parser.add_argument("question", help="Natural language question about the cricket data")
    nl_query_parser.add_argument("--db-path", default="cricket.duckdb", help="Path to DuckDB database file")
    
    # Warehouse info command
    info_parser = subparsers.add_parser("info", help="Get information about the data warehouse schema")
    info_parser.add_argument("--db-path", default="cricket.duckdb", help="Path to DuckDB database file")
    
    # Views command
    views_parser = subparsers.add_parser("views", help="Manage predefined and custom views")
    views_parser.add_argument("--db-path", default="cricket.duckdb", help="Path to DuckDB database file")
    views_subparsers = views_parser.add_subparsers(dest="views_command", help="View management commands")
    
    # List views
    views_subparsers.add_parser("list", help="List all available views")
    
    # List predefined views
    views_subparsers.add_parser("predefined", help="List predefined views with descriptions")
    
    # Create custom view
    create_view_parser = views_subparsers.add_parser("create", help="Create a custom view")
    create_view_parser.add_argument("name", help="Name of the view to create")
    create_view_parser.add_argument("sql", help="SQL query for the view")
    
    # Create view from natural language
    create_nl_view_parser = views_subparsers.add_parser("create-nl", help="Create a view from a natural language description")
    create_nl_view_parser.add_argument("description", help="Natural language description of the view to create")
    create_nl_view_parser.add_argument("--db-path", default="cricket.duckdb", help="Path to DuckDB database file")
    
    # Show view definition
    show_view_parser = views_subparsers.add_parser("show", help="Show the definition of a view")
    show_view_parser.add_argument("name", help="Name of the view to show")
    
    # Serve command
    serve_parser = subparsers.add_parser("serve", help="Start the web service API")
    serve_parser.add_argument("--host", default="127.0.0.1", help="Host to bind the server to")
    serve_parser.add_argument("--port", type=int, default=8000, help="Port to bind the server to")
    serve_parser.add_argument("--db-path", default="cricket.duckdb", help="Path to DuckDB database file")
    
    args = parser.parse_args()
    
    if args.command == "ingest":
        db = CricketDB(args.db_path)
        try:
            db.ingest_directory(args.directory)
            print(f"Successfully ingested data from {args.directory} into {args.db_path}")
        finally:
            db.close()
    
    elif args.command == "query":
        db = CricketDB(args.db_path)
        try:
            results = db.query(args.sql)
            for row in results:
                print(row)
        finally:
            db.close()
    
    elif args.command == "ask":
        # For now, we'll provide a simple demonstration without DSPy
        print(f"Question: {args.question}")
        print("Note: DSPy integration is not fully implemented in this demo version.")
        print("In a full implementation, this would use DSPy agents to convert natural language to SQL.")
        print("\nData Warehouse Information:")
        db = CricketDB(args.db_path)
        try:
            warehouse_info = db.get_warehouse_info()
            print(warehouse_info)
        finally:
            db.close()
        
        # Simple example responses
        if "top batsmen" in args.question.lower() or "runs scored" in args.question.lower():
            print("\nExample SQL query that might be generated:")
            print("SELECT batsman, team, match_type, competition, gender, runs_scored FROM batting_performance WHERE match_type = 'ODI' AND competition = 'ICC World Cup' ORDER BY runs_scored DESC LIMIT 10")
        elif "best bowler" in args.question.lower() or "wickets" in args.question.lower():
            print("\nExample SQL query that might be generated:")
            print("SELECT bowler, team, match_type, competition, gender, wickets_taken FROM bowling_performance WHERE match_type = 'Test' AND gender = 'male' ORDER BY wickets_taken DESC LIMIT 10")
        else:
            print("\nExample SQL query that might be generated:")
            print("SELECT * FROM matches WHERE match_type = 'T20' LIMIT 5")
    
    elif args.command == "info":
        db = CricketDB(args.db_path)
        try:
            warehouse_info = db.get_warehouse_info()
            print(warehouse_info)
        finally:
            db.close()
    
    elif args.command == "views":
        db = CricketDB(args.db_path)
        try:
            if args.views_command == "list":
                views = db.list_views()
                print("Available views:")
                for view in views:
                    print(f"  - {view}")
            
            elif args.views_command == "predefined":
                print("Predefined views for cricket analytics:")
                print("  - batting_performance: Batting statistics including runs, average, strike rate, etc.")
                print("  - bowling_performance: Bowling statistics including wickets, economy, average, etc.")
                print("  - partnerships: Partnership data between batsmen")
                print("  - match_summary: Summary information for each match")
                print("  - fantasy_points: Fantasy cricket points calculation for players")
            
            elif args.views_command == "create":
                db.create_custom_view(args.name, args.sql)
                print(f"Successfully created view '{args.name}'")
            
            elif args.views_command == "create-nl":
                # For now, we'll provide a simple demonstration without DSPy
                print(f"Description: {args.description}")
                print("Note: DSPy integration is not fully implemented in this demo version.")
                print("In a full implementation, this would use DSPy agents to convert natural language to SQL.")
                print("\nData Warehouse Information:")
                warehouse_info = db.get_warehouse_info()
                print(warehouse_info)
                
                # Simple example responses
                if "strike rate" in args.description.lower():
                    print("\nExample view name: high_sr_batsmen")
                    print("Example SQL query that might be generated:")
                    print("SELECT * FROM batting_performance WHERE strike_rate > 150 AND match_type = 'ODI'")
                elif "economy" in args.description.lower():
                    print("\nExample view name: best_economy_bowlers")
                    print("Example SQL query that might be generated:")
                    print("SELECT * FROM bowling_performance WHERE economy_rate < 5.0 AND gender = 'male'")
                else:
                    print("\nExample view name: custom_view")
                    print("Example SQL query that might be generated:")
                    print("SELECT * FROM matches WHERE competition = 'The Ashes'")
            
            elif args.views_command == "show":
                definition = db.get_view_definition(args.name)
                if definition:
                    print(f"View '{args.name}' definition:")
                    print(definition)
                else:
                    print(f"View '{args.name}' not found")
            
            else:
                views_parser.print_help()
        finally:
            db.close()
    
    elif args.command == "serve":
        import uvicorn
        from cricketlogic.api import app as api_app
        
        # Pass the db_path to the API app
        api_app.state.db_path = args.db_path
        
        uvicorn.run(api_app, host=args.host, port=args.port)
    
    else:
        parser.print_help()

if __name__ == "__main__":
    main()