from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Any
from cricketlogic.core import CricketDB

app = FastAPI(title="CricketLogic API", description="API for the DuckDB-based cricket data warehouse")

class QueryRequest(BaseModel):
    sql: str

class QueryResponse(BaseModel):
    results: List[Any]

@app.post("/query", response_model=QueryResponse)
def query_database(query: QueryRequest):
    """Execute a SQL query against the cricket database."""
    db = CricketDB(app.state.db_path)
    try:
        results = db.query(query.sql)
        return QueryResponse(results=results)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()

@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}

@app.get("/tables")
def list_tables():
    """List all tables in the database."""
    db = CricketDB(app.state.db_path)
    try:
        results = db.query("SHOW TABLES")
        return {"tables": [row[0] for row in results]}
    finally:
        db.close()

@app.get("/schema/{table_name}")
def get_table_schema(table_name: str):
    """Get the schema of a specific table."""
    db = CricketDB(app.state.db_path)
    try:
        results = db.query(f"DESCRIBE {table_name}")
        return {"table": table_name, "schema": results}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()