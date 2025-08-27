from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Any, Dict
from cricketlogic.core import CricketDB

app = FastAPI(title="CricketLogic API", description="API for the DuckDB-based cricket data warehouse")

class QueryRequest(BaseModel):
    sql: str

class QueryResponse(BaseModel):
    results: List[Any]

class ViewCreateRequest(BaseModel):
    name: str
    sql: str

class ViewListResponse(BaseModel):
    views: List[str]

class ViewDefinitionResponse(BaseModel):
    name: str
    definition: str

class NaturalLanguageQueryRequest(BaseModel):
    question: str

class NaturalLanguageQueryResponse(BaseModel):
    question: str
    warehouse_info: str
    note: str
    example_sql: str

class NaturalLanguageViewRequest(BaseModel):
    description: str

class NaturalLanguageViewResponse(BaseModel):
    description: str
    warehouse_info: str
    note: str
    example_view_name: str
    example_sql: str

class WarehouseInfoResponse(BaseModel):
    info: str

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

@app.post("/ask", response_model=NaturalLanguageQueryResponse)
def ask_question(query: NaturalLanguageQueryRequest):
    """Ask a natural language question about the cricket data."""
    # Get warehouse information
    db = CricketDB(app.state.db_path)
    try:
        warehouse_info = db.get_warehouse_info()
    finally:
        db.close()
    
    # For now, we'll provide a simple demonstration without DSPy
    note = "Note: DSPy integration is not fully implemented in this demo version. In a full implementation, this would use DSPy agents to convert natural language to SQL."
    
    # Simple example responses
    if "top batsmen" in query.question.lower() or "runs scored" in query.question.lower():
        example_sql = "SELECT batsman, team, match_type, competition, gender, runs_scored FROM batting_performance WHERE match_type = 'ODI' AND competition = 'ICC World Cup' ORDER BY runs_scored DESC LIMIT 10"
    elif "best bowler" in query.question.lower() or "wickets" in query.question.lower():
        example_sql = "SELECT bowler, team, match_type, competition, gender, wickets_taken FROM bowling_performance WHERE match_type = 'Test' AND gender = 'male' ORDER BY wickets_taken DESC LIMIT 10"
    else:
        example_sql = "SELECT * FROM matches WHERE match_type = 'T20' LIMIT 5"
    
    return NaturalLanguageQueryResponse(
        question=query.question,
        warehouse_info=warehouse_info,
        note=note,
        example_sql=example_sql
    )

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

@app.get("/info", response_model=WarehouseInfoResponse)
def get_warehouse_info():
    """Get information about the data warehouse schema."""
    db = CricketDB(app.state.db_path)
    try:
        info = db.get_warehouse_info()
        return WarehouseInfoResponse(info=info)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()

@app.get("/views", response_model=ViewListResponse)
def list_views():
    """List all views in the database."""
    db = CricketDB(app.state.db_path)
    try:
        views = db.list_views()
        return ViewListResponse(views=views)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()

@app.get("/views/predefined")
def list_predefined_views():
    """List predefined views with descriptions."""
    return {
        "views": [
            {
                "name": "batting_performance",
                "description": "Batting statistics including runs, average, strike rate, etc."
            },
            {
                "name": "bowling_performance",
                "description": "Bowling statistics including wickets, economy, average, etc."
            },
            {
                "name": "partnerships",
                "description": "Partnership data between batsmen"
            },
            {
                "name": "match_summary",
                "description": "Summary information for each match"
            },
            {
                "name": "fantasy_points",
                "description": "Fantasy cricket points calculation for players"
            }
        ]
    }

@app.post("/views")
def create_view(view: ViewCreateRequest):
    """Create a custom view in the database."""
    db = CricketDB(app.state.db_path)
    try:
        db.create_custom_view(view.name, view.sql)
        return {"message": f"View '{view.name}' created successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()

@app.post("/views/natural-language", response_model=NaturalLanguageViewResponse)
def create_view_natural_language(view: NaturalLanguageViewRequest):
    """Create a view from a natural language description."""
    # Get warehouse information
    db = CricketDB(app.state.db_path)
    try:
        warehouse_info = db.get_warehouse_info()
    finally:
        db.close()
    
    # For now, we'll provide a simple demonstration without DSPy
    note = "Note: DSPy integration is not fully implemented in this demo version. In a full implementation, this would use DSPy agents to convert natural language to SQL."
    
    # Simple example responses
    if "strike rate" in view.description.lower():
        example_view_name = "high_sr_batsmen"
        example_sql = "SELECT * FROM batting_performance WHERE strike_rate > 150 AND match_type = 'ODI'"
    elif "economy" in view.description.lower():
        example_view_name = "best_economy_bowlers"
        example_sql = "SELECT * FROM bowling_performance WHERE economy_rate < 5.0 AND gender = 'male'"
    else:
        example_view_name = "custom_view"
        example_sql = "SELECT * FROM matches WHERE competition = 'The Ashes'"
    
    return NaturalLanguageViewResponse(
        description=view.description,
        warehouse_info=warehouse_info,
        note=note,
        example_view_name=example_view_name,
        example_sql=example_sql
    )

@app.get("/views/{view_name}", response_model=ViewDefinitionResponse)
def get_view_definition(view_name: str):
    """Get the SQL definition of a view."""
    db = CricketDB(app.state.db_path)
    try:
        definition = db.get_view_definition(view_name)
        if definition:
            return ViewDefinitionResponse(name=view_name, definition=definition)
        else:
            raise HTTPException(status_code=404, detail=f"View '{view_name}' not found")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()