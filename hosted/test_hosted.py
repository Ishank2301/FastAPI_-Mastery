"""Run against an explicitly supplied disposable PostgreSQL cluster."""
import os
import secrets
import uuid
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

import main


def test_config():
    with patch.dict(os.environ, DATABASE_URL="", PRACTICE_KEY=""):
        with pytest.raises(RuntimeError, match="DATABASE_URL"), TestClient(main.app):
            pass


def test_database():
    url = os.getenv("PRACTICE_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Dedicated PostgreSQL test database required")
    schema = "test_" + uuid.uuid4().hex
    secret = secrets.token_urlsafe(48)
    headers = {"Authorization": "Bearer " + secret}
    with patch.dict(os.environ, DATABASE_URL=url, PRACTICE_KEY=secret):
        with main.connect() as db:
            db.execute("CREATE SCHEMA " + schema)
        try:
            with patch.dict(os.environ, PGOPTIONS="-c search_path=" + schema), TestClient(main.app) as client:
                assert client.get("/view").status_code == 401
                client.headers.update(headers)
                for label in ("  ", "x" * 101):
                    assert client.post("/entries", json={"label": label}).status_code == 422
                response = client.post("/entries", json={"label": "x" * 100})
                assert response.status_code == 201
                path = "/entries/" + response.json()["id"]
                assert client.delete("/entries/bad").status_code == 422
                assert client.delete(path).status_code == 200
                assert client.delete(path).status_code == 404
                with main.connect() as db:
                    db.execute("INSERT INTO practice SELECT md5(i::text)::uuid,i::text,now() FROM generate_series(1,101) i")
                first = client.get("/view").json()
                last = client.get("/view", params=first["next"]).json()
                assert len(first["items"]) == 100 and last["next"] is None
                assert len({r["id"] for r in first["items"] + last["items"]}) == 101
                with patch.object(main, "connect", side_effect=main.psycopg.OperationalError("private")):
                    r = client.get("/view")
                    assert r.status_code == 503 and "private" not in r.text
        finally:
            with main.connect() as db:
                db.execute("DROP SCHEMA " + schema + " CASCADE")
