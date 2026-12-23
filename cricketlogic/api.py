from datetime import datetime
import hmac
import os
import time
from typing import Any, Dict, List

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from google.oauth2 import id_token as google_id_token
from google.auth.transport import requests as google_requests

from cricketlogic.core import CricketDB
from cricketlogic.agents import CricketQueryModule, ViewCreationModule
from cricketlogic.downloader import CricsheetDownloader
from cricketlogic.utils import ensure_safe_select

app = FastAPI(title="CricketLogic API", description="API for the DuckDB-based cricket data warehouse")
app.state.db_path = "cricket.duckdb"
app.state.api_token = os.environ.get("CRICKETLOGIC_API_TOKEN")
app.state.google_client_id = os.environ.get("GOOGLE_CLIENT_ID")

DEFAULT_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:5175",
    "http://localhost:5176",
]


def cors_origins_from_env() -> List[str]:
    """Allowed browser origins: CRICKETLOGIC_CORS_ORIGINS (comma-separated) or the dev defaults."""
    raw = os.environ.get("CRICKETLOGIC_CORS_ORIGINS")
    if raw is None:
        return list(DEFAULT_CORS_ORIGINS)
    return [origin.strip() for origin in raw.split(",") if origin.strip() and origin.strip() != "*"]


# CORS: an explicit list of origins. The API authenticates with a bearer token
# in the Authorization header, not cookies, so credentials are not allowed.
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins_from_env(),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


class QueryRequest(BaseModel):
    sql: str


class QueryResponse(BaseModel):
    columns: List[str]
    results: List[Dict[str, Any]]
    row_count: int
    execution_time_ms: float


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
    answer: str
    sql: str
    results: List[Dict[str, Any]]
    note: str | None = None


class NaturalLanguageViewRequest(BaseModel):
    description: str


class NaturalLanguageViewResponse(BaseModel):
    view_name: str
    sql: str
    message: str


class WarehouseInfoResponse(BaseModel):
    tables: List[str]
    views: List[str]
    total_matches: int
    total_players: int
    schema_info: str


class TableSchemaResponse(BaseModel):
    table: str
    schema: List[Dict[str, Any]]


class TableListResponse(BaseModel):
    tables: List[str]


class HealthResponse(BaseModel):
    status: str
    timestamp: str


class DownloadRequest(BaseModel):
    days: int = 7
    format: str = "yaml"


class DownloadResponse(BaseModel):
    status: str
    new_matches: int
    total_matches: int
    message: str


security = HTTPBearer(auto_error=False)
GOOGLE_AUTH_REQUEST = google_requests.Request()


def _get_db() -> CricketDB:
    return CricketDB(app.state.db_path)


def _get_query_db() -> CricketDB:
    """Open the database for running caller-supplied SQL.

    External access (reading files or URLs with read_csv, read_parquet, etc.,
    and installing or loading extensions) is switched off for the connection.
    DuckDB does not allow switching it back on.
    """
    db = _get_db()
    db.disable_external_access()
    return db


def _format_query_results(result) -> tuple[List[str], List[Dict[str, Any]]]:
    columns = [col[0] for col in (result.description or [])]
    rows = result.fetchall()
    formatted = [
        {columns[idx]: row[idx] for idx in range(len(columns))}
        for row in rows
    ]
    return columns, formatted


def _ensure_safe_select_http(sql: str):
    """
    Wrapper around ensure_safe_select that raises HTTPException instead of ValueError.
    """
    try:
        ensure_safe_select(sql)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


def require_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    google_client_id = getattr(app.state, "google_client_id", None)
    static_token = getattr(app.state, "api_token", None)
    if google_client_id:
        if not credentials or credentials.scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Google ID token required")
        try:
            idinfo = google_id_token.verify_oauth2_token(
                credentials.credentials,
                GOOGLE_AUTH_REQUEST,
                google_client_id,
            )
            # Optional issuer check
            if idinfo.get("iss") not in {"accounts.google.com", "https://accounts.google.com"}:
                raise HTTPException(status_code=401, detail="Invalid token issuer")
            return idinfo
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=401, detail=f"Invalid Google ID token: {exc}")
    if static_token:
        if not credentials or credentials.scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Bearer token required")
        if not hmac.compare_digest(credentials.credentials.encode(), static_token.encode()):
            raise HTTPException(status_code=401, detail="Invalid API token")
        return {"token": static_token}
    raise HTTPException(status_code=503, detail="Authentication is not configured")


PROTECTED = [Depends(require_token)]


@app.post("/query", response_model=QueryResponse, dependencies=PROTECTED)
def query_database(query: QueryRequest):
    """Execute a SQL query against the cricket database."""
    _ensure_safe_select_http(query.sql)
    db = _get_query_db()
    try:
        start = time.perf_counter()
        result = db.conn.execute(query.sql)
        columns, formatted = _format_query_results(result)
        duration = (time.perf_counter() - start) * 1000
        return QueryResponse(
            columns=columns,
            results=formatted,
            row_count=len(formatted),
            execution_time_ms=duration
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()


@app.post("/ask", response_model=NaturalLanguageQueryResponse, dependencies=PROTECTED)
def ask_question(query: NaturalLanguageQueryRequest):
    """Ask a natural language question about the cricket data."""
    db = _get_query_db()
    try:
        query_module = CricketQueryModule(app.state.db_path)
        result = query_module.forward(query.question)

        # Execute SQL to get formatted results
        try:
            sql_result = db.conn.execute(result.sql_query)
            _, formatted = _format_query_results(sql_result)
        except Exception:
            formatted = []

        return NaturalLanguageQueryResponse(
            answer=result.answer,
            sql=result.sql_query,
            results=formatted,
            note=None
        )
    finally:
        db.close()


@app.get("/health", response_model=HealthResponse)
def health_check():
    """Health check endpoint."""
    return HealthResponse(status="ok", timestamp=datetime.utcnow().isoformat() + "Z")


@app.get("/tables", response_model=TableListResponse)
def list_tables():
    """List all tables in the database (no auth required)."""
    db = _get_db()
    try:
        tables = db.get_tables()
        return TableListResponse(tables=tables)
    finally:
        db.close()


@app.get("/schema/{table_name}", response_model=TableSchemaResponse)
def get_table_schema(table_name: str):
    """Get the schema of a specific table (no auth required)."""
    db = _get_db()
    try:
        schema = db.describe_table(table_name)
        return TableSchemaResponse(table=table_name, schema=schema)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()


@app.get("/info", response_model=WarehouseInfoResponse)
def get_warehouse_info():
    """Get information about the data warehouse schema (no auth required)."""
    db = _get_db()
    try:
        tables = db.get_tables()
        views = db.list_views()
        total_matches = db.conn.execute("SELECT COUNT(*) FROM matches").fetchone()[0]
        total_players = db.conn.execute("SELECT COUNT(*) FROM players").fetchone()[0]
        schema_info = db.get_warehouse_info()
        return WarehouseInfoResponse(
            tables=tables,
            views=views,
            total_matches=total_matches,
            total_players=total_players,
            schema_info=schema_info
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()


@app.get("/views", response_model=ViewListResponse)
def list_views():
    """List all views in the database (no auth required)."""
    db = _get_db()
    try:
        views = db.list_views()
        return ViewListResponse(views=views)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()


@app.get("/views/predefined")
def list_predefined_views():
    """List predefined views with descriptions (no auth required)."""
    return {
        "views": [
            {
                "name": "batting_performance",
                "description": "Batting statistics including runs, average, strike rate, etc.",
                "columns": ["batsman", "team", "match_type", "runs_scored", "strike_rate"]
            },
            {
                "name": "bowling_performance",
                "description": "Bowling statistics including wickets, economy, average, etc.",
                "columns": ["bowler", "team", "match_type", "wickets_taken", "economy_rate"]
            },
            {
                "name": "partnerships",
                "description": "Partnership data between batsmen",
                "columns": ["team", "batsman1", "batsman2", "partnership_runs", "balls_faced"]
            },
            {
                "name": "match_summary",
                "description": "Summary information for each match",
                "columns": ["match_id", "match_type", "competition", "venue", "match_outcome"]
            },
            {
                "name": "fantasy_points",
                "description": "Fantasy cricket points calculation for players",
                "columns": ["player", "team", "match_type", "batting_points", "total_fantasy_points"]
            }
        ]
    }


@app.post("/views", dependencies=PROTECTED)
def create_view(view: ViewCreateRequest):
    """Create a custom view in the database."""
    _ensure_safe_select_http(view.sql)
    db = _get_query_db()
    try:
        db.create_custom_view(view.name, view.sql)
        return {"message": f"View '{view.name}' created successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()


@app.post("/views/natural-language", response_model=NaturalLanguageViewResponse, dependencies=PROTECTED)
def create_view_natural_language(view: NaturalLanguageViewRequest):
    """Create a view from a natural language description."""
    view_module = ViewCreationModule(app.state.db_path)
    result = view_module.forward(view.description)

    return NaturalLanguageViewResponse(
        view_name=result.view_name,
        sql=result.sql_query,
        message=result.message
    )


@app.get("/views/{view_name}", response_model=ViewDefinitionResponse)
def get_view_definition(view_name: str):
    """Get the SQL definition of a view (no auth required)."""
    db = _get_db()
    try:
        definition = db.get_view_definition(view_name)
        if definition:
            return ViewDefinitionResponse(name=view_name, definition=definition)
        raise HTTPException(status_code=404, detail=f"View '{view_name}' not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()


@app.post("/download/auto-update", response_model=DownloadResponse, dependencies=PROTECTED)
def auto_update_database(request: DownloadRequest):
    """
    Auto-update the database with recent matches from cricsheet.org.

    This endpoint downloads recent matches (2, 7, or 30 days) and ingests them.
    Recommended for keeping your database up to date.
    """
    if request.days not in [2, 7, 30]:
        raise HTTPException(status_code=400, detail="Days must be 2, 7, or 30")

    if request.format not in ["yaml", "json"]:
        raise HTTPException(status_code=400, detail="Format must be 'yaml' or 'json'")

    try:
        downloader = CricsheetDownloader(app.state.db_path)
        new_matches = downloader.auto_update(days=request.days, format=request.format)

        # Get total matches count
        db = _get_db()
        try:
            total_matches = db.conn.execute("SELECT COUNT(*) FROM matches").fetchone()[0]
        finally:
            db.close()

        return DownloadResponse(
            status="success",
            new_matches=new_matches,
            total_matches=total_matches,
            message=f"Successfully downloaded and ingested {new_matches} new matches from the last {request.days} days"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Download failed: {str(e)}")
