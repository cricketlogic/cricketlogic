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