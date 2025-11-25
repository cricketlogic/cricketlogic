"""
Shared utility functions for CricketLogic.
"""
import re


SAFE_QUERY_PATTERN = re.compile(r"^(select|with)\b", re.IGNORECASE)


def ensure_safe_select(sql: str):
    """
    Validate that a SQL query is a safe SELECT or WITH statement.

    Args:
        sql: SQL query string to validate

    Raises:
        ValueError: If the query is not a safe SELECT statement
    """
    if not sql:
        raise ValueError("SQL query cannot be empty")

    normalized = sql.strip().rstrip(";")

    if ";" in normalized:
        raise ValueError("Only single SELECT statements are allowed")

    leading = normalized.lstrip("(").strip()

    if not SAFE_QUERY_PATTERN.match(leading):
        raise ValueError("Only SELECT statements are allowed")
