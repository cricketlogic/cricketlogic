import os
import re

import dspy
from typing import List, Dict, Any, Tuple
from cricketlogic.core import CricketDB

SAFE_QUERY_PATTERN = re.compile(r"^(select|with)\b", re.IGNORECASE)


def configure_dspy_from_env():
    """Configure DSPy LM if environment variables are set.

    Supports both OpenAI and Anthropic (Claude) models:
    - For Claude: set CRICKETLOGIC_DSPY_MODEL to a Claude model (e.g., 'claude-3-5-sonnet-20241022')
    - For OpenAI: set CRICKETLOGIC_DSPY_MODEL to an OpenAI model (e.g., 'gpt-4')

    Optionally set CRICKETLOGIC_DSPY_PROVIDER to 'anthropic' or 'openai' to override auto-detection.
    """
    model = os.environ.get("CRICKETLOGIC_DSPY_MODEL")
    api_key = os.environ.get("CRICKETLOGIC_DSPY_API_KEY")
    provider = os.environ.get("CRICKETLOGIC_DSPY_PROVIDER", "").lower()

    if not model or not api_key:
        return

    # Auto-detect provider from model name if not explicitly set
    if not provider:
        if model.startswith("claude"):
            provider = "anthropic"
        elif model.startswith("gpt") or model.startswith("o1"):
            provider = "openai"
        else:
            # Default to openai for backwards compatibility
            provider = "openai"

    try:
        if provider == "anthropic":
            anthropic_cls = getattr(dspy, "Claude", None)
            if anthropic_cls is None:
                print("DSPy Claude backend unavailable; skipping LM configuration")
                return
            dspy.settings.configure(lm=anthropic_cls(model=model, api_key=api_key))
            print(f"Configured DSPy with Claude model: {model}")
        else:  # openai
            openai_cls = getattr(dspy, "OpenAI", None)
            if openai_cls is None:
                print("DSPy OpenAI backend unavailable; skipping LM configuration")
                return
            dspy.settings.configure(lm=openai_cls(model=model, api_key=api_key))
            print(f"Configured DSPy with OpenAI model: {model}")
    except Exception as exc:  # pragma: no cover - defensive logging
        print(f"Failed to configure DSPy LM: {exc}")


def _ensure_safe_select(sql: str):
    if not sql:
        raise ValueError("SQL query cannot be empty")
    normalized = sql.strip().rstrip(";")
    if ";" in normalized:
        raise ValueError("Only single SELECT statements are allowed")
    leading = normalized.lstrip("(").strip()
    if not SAFE_QUERY_PATTERN.match(leading):
        raise ValueError("Only SELECT statements are allowed")


def _suggest_query(question: str) -> Tuple[str, str]:
    lower = question.lower()
    if "top batsmen" in lower or "runs scored" in lower:
        return (
            "Top batsmen by runs in ODI World Cup matches",
            "SELECT batsman, team, match_type, competition, gender, runs_scored "
            "FROM batting_performance "
            "WHERE match_type = 'ODI' AND competition = 'ICC World Cup' "
            "ORDER BY runs_scored DESC LIMIT 10"
        )
    if "best bowler" in lower or "wickets" in lower:
        return (
            "Best bowlers in male Test matches",
            "SELECT bowler, team, match_type, competition, gender, wickets_taken "
            "FROM bowling_performance "
            "WHERE match_type = 'Test' AND gender = 'male' "
            "ORDER BY wickets_taken DESC LIMIT 10"
        )
    if "venue" in lower:
        return (
            "Matches grouped by venue",
            "SELECT venue, city, COUNT(*) AS matches_played "
            "FROM matches WHERE venue IS NOT NULL "
            "GROUP BY venue, city ORDER BY matches_played DESC LIMIT 10"
        )
    return (
        "Recent T20 matches",
        "SELECT * FROM matches WHERE match_type = 'T20' LIMIT 5"
    )


def _suggest_view(description: str) -> Tuple[str, str]:
    lower = description.lower()
    if "strike rate" in lower:
        return (
            "high_sr_batsmen",
            "SELECT * FROM batting_performance WHERE strike_rate > 150 AND match_type = 'ODI'"
        )
    if "economy" in lower:
        return (
            "best_economy_bowlers",
            "SELECT * FROM bowling_performance WHERE economy_rate < 5.0 AND gender = 'male'"
        )
    return (
        "custom_view",
        "SELECT * FROM matches WHERE competition = 'The Ashes'"
    )

configure_dspy_from_env()


class CricketDataRetriever(dspy.Retrieve):
    """Custom retriever for cricket data warehouse."""
    
    def __init__(self, db_path: str):
        super().__init__()
        self.db_path = db_path
    
    def forward(self, query: str, k: int = 10) -> List[Dict[str, Any]]:
        """Execute a SQL query against the cricket database."""
        db = CricketDB(self.db_path)
        try:
            # For now, we'll assume the query is already a valid SQL query
            # In a more advanced implementation, we would parse natural language to SQL
            results = db.query(query)
            # Convert results to list of dictionaries
            return [{"result": str(row)} for row in results]
        finally:
            db.close()


class CricketQuerySignature(dspy.Signature):
    """Signature for answering cricket queries based on data warehouse."""
    warehouse_info = dspy.InputField(desc="Detailed information about the cricket data warehouse schema and structure")
    query = dspy.InputField(desc="Natural language query about cricket data")
    sql_query = dspy.OutputField(desc="SQL query to execute against the cricket data warehouse, considering match_type, competition, and gender filtering when appropriate")
    answer = dspy.OutputField(desc="Answer to the query based on the data")


class CricketQueryModule(dspy.Module):
    """Module for answering cricket queries using the data warehouse."""
    
    def __init__(self, db_path: str):
        super().__init__()
        self.db_path = db_path
        self.retriever = CricketDataRetriever(db_path)
        self.generate_answer = dspy.ChainOfThought(CricketQuerySignature)
    
    def forward(self, query: str):
        # Get warehouse information
        db = CricketDB(self.db_path)
        try:
            warehouse_info = db.get_warehouse_info()
        finally:
            db.close()
        
        # Generate SQL query and answer
        generated_answer = None
        sql_query = None
        try:
            response = self.generate_answer(warehouse_info=warehouse_info, query=query)
            generated_answer = getattr(response, "answer", None)
            sql_query = getattr(response, "sql_query", None)
        except Exception as exc:
            print(f"DSPy generation failed, falling back to heuristic SQL: {exc}")
        
        if not sql_query:
            generated_answer, sql_query = _suggest_query(query)
        
        _ensure_safe_select(sql_query)
        
        # Execute the SQL query against the database
        db = CricketDB(self.db_path)
        try:
            sql_results = db.query(sql_query)
        finally:
            db.close()
        
        # Format the results into a final answer
        results_str = "\n".join([str(row) for row in sql_results])
        answer_text = generated_answer or "SQL execution results"
        final_answer = f"{answer_text}\n\nSQL:\n{sql_query}\n\nResults:\n{results_str}"
        
        return dspy.Prediction(answer=final_answer, sql_query=sql_query)


class ViewCreationSignature(dspy.Signature):
    """Signature for creating new views based on natural language."""
    warehouse_info = dspy.InputField(desc="Detailed information about the cricket data warehouse schema and structure")
    description = dspy.InputField(desc="Natural language description of the view to create, considering match_type, competition, and gender filtering when appropriate")
    view_name = dspy.OutputField(desc="Name for the new view")
    sql_query = dspy.OutputField(desc="SQL query for the new view")


class ViewCreationModule(dspy.Module):
    """Module for creating new views based on natural language descriptions."""
    
    def __init__(self, db_path: str):
        super().__init__()
        self.db_path = db_path
        self.generate_view = dspy.ChainOfThought(ViewCreationSignature)
    
    def forward(self, description: str):
        # Get warehouse information
        db = CricketDB(self.db_path)
        try:
            warehouse_info = db.get_warehouse_info()
        finally:
            db.close()
        
        # Generate view name and SQL query
        view_name = None
        sql_query = None
        try:
            response = self.generate_view(warehouse_info=warehouse_info, description=description)
            view_name = getattr(response, "view_name", None)
            sql_query = getattr(response, "sql_query", None)
        except Exception as exc:
            print(f"DSPy view generation failed, falling back to heuristic SQL: {exc}")
        
        if not view_name or not sql_query:
            view_name, sql_query = _suggest_view(description)
        
        _ensure_safe_select(sql_query)
        
        # Validate the SQL query by attempting to create the view
        db = CricketDB(self.db_path)
        try:
            # Try to create the view to validate the SQL
            db.create_custom_view(view_name, sql_query)
            validation_result = "Valid"
            message = f"Successfully created view '{view_name}'"
        except Exception as e:
            validation_result = "Invalid"
            message = f"Failed to create view: {str(e)}"
        finally:
            db.close()
        
        return dspy.Prediction(
            view_name=view_name,
            sql_query=sql_query,
            validation=validation_result,
            message=message
        )
