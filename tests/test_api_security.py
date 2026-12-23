"""Authentication, DuckDB external-access and CORS settings of the HTTP API."""

import pytest
from fastapi.testclient import TestClient

from cricketlogic import api
from cricketlogic.core import CricketDB

TOKEN = "test-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_path = str(tmp_path / "cricket.duckdb")
    CricketDB(db_path).close()
    monkeypatch.setattr(api.app.state, "db_path", db_path, raising=False)
    monkeypatch.setattr(api.app.state, "api_token", TOKEN, raising=False)
    monkeypatch.setattr(api.app.state, "google_client_id", None, raising=False)
    return TestClient(api.app)


@pytest.mark.parametrize("method,path,body", [
    ("post", "/query", {"sql": "SELECT 1 AS x"}),
    ("post", "/views", {"name": "v1", "sql": "SELECT 1 AS x"}),
    ("post", "/download/auto-update", {"days": 7, "format": "yaml"}),
])
def test_write_and_query_endpoints_require_token(client, method, path, body):
    assert getattr(client, method)(path, json=body).status_code == 401
    bad = {"Authorization": "Bearer wrong"}
    assert getattr(client, method)(path, json=body, headers=bad).status_code == 401


def test_query_with_token(client):
    r = client.post("/query", json={"sql": "SELECT 1 AS x"}, headers=AUTH)
    assert r.status_code == 200
    assert r.json()["results"] == [{"x": 1}]


def test_create_view_with_token(client):
    r = client.post("/views", json={"name": "v1", "sql": "SELECT 1 AS x"}, headers=AUTH)
    assert r.status_code == 200


def test_query_cannot_read_local_files(client, tmp_path):
    secret = tmp_path / "secret.csv"
    secret.write_text("a\nhidden\n")
    for sql in [
        f"SELECT * FROM read_csv_auto('{secret}')",
        f"SELECT * FROM '{secret}'",
    ]:
        r = client.post("/query", json={"sql": sql}, headers=AUTH)
        assert r.status_code == 400
        assert "hidden" not in r.text


def test_view_cannot_read_local_files(client, tmp_path):
    secret = tmp_path / "secret.csv"
    secret.write_text("a\nhidden\n")
    r = client.post("/views", json={"name": "leak", "sql": f"SELECT * FROM read_csv_auto('{secret}')"},
                    headers=AUTH)
    assert r.status_code == 400


def test_cors_allows_listed_origin_without_credentials(client):
    r = client.options("/query", headers={
        "Origin": "http://localhost:5173",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "authorization,content-type",
    })
    assert r.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert "access-control-allow-credentials" not in r.headers


def test_cors_rejects_other_origins(client):
    r = client.get("/health", headers={"Origin": "https://example.com"})
    assert "access-control-allow-origin" not in r.headers


def test_cors_origins_from_env(monkeypatch):
    monkeypatch.delenv("CRICKETLOGIC_CORS_ORIGINS", raising=False)
    assert api.cors_origins_from_env() == api.DEFAULT_CORS_ORIGINS
    monkeypatch.setenv("CRICKETLOGIC_CORS_ORIGINS", "https://a.example, *, https://b.example")
    assert api.cors_origins_from_env() == ["https://a.example", "https://b.example"]
