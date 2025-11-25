import argparse
import os
from cricketlogic.core import CricketDB
from cricketlogic.agents import CricketQueryModule, ViewCreationModule
from cricketlogic.downloader import CricsheetDownloader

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
    
    # Download command
    download_parser = subparsers.add_parser("download", help="Download matches from cricsheet.org")
    download_parser.add_argument("--db-path", default="cricket.duckdb", help="Path to DuckDB database file")
    download_subparsers = download_parser.add_subparsers(dest="download_command", help="Download commands")

    # Auto-update (recommended)
    auto_update_parser = download_subparsers.add_parser("auto-update", help="Auto-update database with recent matches (recommended)")
    auto_update_parser.add_argument("--days", type=int, default=7, choices=[2, 7, 30], help="Number of days to look back (default: 7)")
    auto_update_parser.add_argument("--format", default="yaml", choices=["yaml", "json"], help="File format (default: yaml)")

    # Download all matches
    all_parser = download_subparsers.add_parser("all", help="Download all available matches")
    all_parser.add_argument("--format", default="yaml", choices=["yaml", "json"], help="File format (default: yaml)")

    # Download recent matches
    recent_parser = download_subparsers.add_parser("recent", help="Download recently added matches")
    recent_parser.add_argument("--days", type=int, default=7, choices=[2, 7, 30], help="Number of days to look back (default: 7)")
    recent_parser.add_argument("--format", default="yaml", choices=["yaml", "json"], help="File format (default: yaml)")

    # Download by match type
    type_parser = download_subparsers.add_parser("by-type", help="Download matches by type (test, odi, t20, etc.)")
    type_parser.add_argument("match_type", help="Match type (e.g., 'test', 'odi', 't20', 'itt20')")
    type_parser.add_argument("--format", default="yaml", choices=["yaml", "json"], help="File format (default: yaml)")

    # Download by competition
    comp_parser = download_subparsers.add_parser("by-competition", help="Download matches by competition (ipl, bbl, psl, etc.)")
    comp_parser.add_argument("competition", help="Competition identifier (e.g., 'ipl', 'bbl', 'psl')")
    comp_parser.add_argument("--format", default="yaml", choices=["yaml", "json"], help="File format (default: yaml)")

    # Download player registry
    registry_parser = download_subparsers.add_parser("registry", help="Download player registry data")

    # Serve command
    serve_parser = subparsers.add_parser("serve", help="Start the web service API")
    serve_parser.add_argument("--host", default="127.0.0.1", help="Host to bind the server to")
    serve_parser.add_argument("--port", type=int, default=8000, help="Port to bind the server to")
    serve_parser.add_argument("--db-path", default="cricket.duckdb", help="Path to DuckDB database file")
    serve_parser.add_argument("--api-token", default=None, help="Bearer token required to access the API (can also be set via CRICKETLOGIC_API_TOKEN)")
    serve_parser.add_argument("--google-client-id", default=None, help="Google OAuth Client ID to verify ID tokens (can also be set via GOOGLE_CLIENT_ID)")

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
        print(f"Question: {args.question}")
        query_module = CricketQueryModule(args.db_path)
        result = query_module.forward(args.question)
        print(result.answer)
    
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
                print(f"Description: {args.description}")
                view_module = ViewCreationModule(args.db_path)
                result = view_module.forward(args.description)
                print(f"\nView name: {result.view_name}")
                print(f"SQL query: {result.sql_query}")
                print(f"Validation: {result.validation}")
                print(result.message)
            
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

    elif args.command == "download":
        downloader = CricsheetDownloader(args.db_path)

        if args.download_command == "auto-update":
            downloader.auto_update(days=args.days, format=args.format)

        elif args.download_command == "all":
            downloader.download_all_matches(format=args.format)

        elif args.download_command == "recent":
            downloader.download_recent_matches(days=args.days, format=args.format)

        elif args.download_command == "by-type":
            downloader.download_by_match_type(match_type=args.match_type, format=args.format)

        elif args.download_command == "by-competition":
            downloader.download_by_competition(competition=args.competition, format=args.format)

        elif args.download_command == "registry":
            stats = downloader.download_player_registry()
            print(f"\nRegistry Statistics:")
            print(f"  Players in registry: {stats['registry_players']}")
            print(f"  Name variations: {stats['name_variations']}")
            print(f"  Matched players: {stats['matched_players']}/{stats['total_players']}")

        else:
            download_parser.print_help()

    elif args.command == "serve":
        import uvicorn
        from cricketlogic.api import app as api_app
        
        # Pass the db_path to the API app
        api_app.state.db_path = args.db_path
        api_token = args.api_token or os.environ.get("CRICKETLOGIC_API_TOKEN")
        google_client_id = args.google_client_id or os.environ.get("GOOGLE_CLIENT_ID")
        if not api_token and not google_client_id:
            raise ValueError("Authentication required. Provide --api-token or --google-client-id (or set env vars).")
        api_app.state.api_token = api_token
        api_app.state.google_client_id = google_client_id
        
        uvicorn.run(api_app, host=args.host, port=args.port)
    
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
