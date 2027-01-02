"""Single-owner practice API backed by an empty, private PostgreSQL table."""
import os
from contextlib import asynccontextmanager
from datetime import datetime
from urllib.parse import urlsplit
from fastapi.responses import JSONResponse
import secrets
import uuid
from pathlib import Path
import psycopg
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field


ROOT = Path(__file__).resolve().parent


def database_url():
    """A missing nonproduction binding must never select the production store."""
    stage = os.environ.get("VERCEL_ENV")
    if stage and stage != "production":
        isolated = os.getenv("ISOLATED_DATABASE_URL")
        if not isolated or isolated == os.getenv("DATABASE_URL"):
            raise RuntimeError("A separate ISOLATED_DATABASE_URL is required")
        return isolated
    return os.getenv("DATABASE_URL", "")


def connect():
    return psycopg.connect(database_url(), connect_timeout=10, prepare_threshold=None)


def owner(authorization: str = Header(default="")):
    token = os.getenv("PRACTICE_KEY", "")
    if len(token) < 40:
        raise HTTPException(503, "Access not configured")
    if not secrets.compare_digest(authorization.encode(), ("Bearer " + token).encode()):
        raise HTTPException(401, "Private API")


@asynccontextmanager
async def lifespan(app):
    url = urlsplit(database_url())
    if url.scheme not in {"postgres", "postgresql"} or not url.hostname:
        raise RuntimeError("Configure DATABASE_URL for PostgreSQL")
    if len(os.environ.get("PRACTICE_KEY", "").strip()) < 40:
        raise RuntimeError("Configure a private PRACTICE_KEY of at least 40 characters")
    try:
        setup()
    except psycopg.Error:
        raise RuntimeError("Storage initialization failed") from None
    yield


app = FastAPI(title="FastAPI practice", lifespan=lifespan)


@app.exception_handler(psycopg.Error)
async def unavailable(request, exc):
    return JSONResponse({"detail": "Storage temporarily unavailable"}, status_code=503)


def setup():
    with connect() as db:
        db.execute("SELECT pg_advisory_xact_lock(735810)")
        db.execute("""CREATE TABLE IF NOT EXISTS practice (
                   id uuid PRIMARY KEY, label text NOT NULL, created timestamptz DEFAULT now())""")
        db.execute("CREATE INDEX IF NOT EXISTS practice_by_date ON practice(created DESC, id DESC)")


@app.get("/")
def home():
    return FileResponse(ROOT / "index.html",headers={"Cache-Control":"no-store"})


@app.get("/about")
def about():
    return {"name": app.title, "routes":[r.path for r in app.routes if hasattr(r,"methods") and r.path not in ("/openapi.json","/redoc","/docs/oauth2-redirect")]}


@app.get("/api/health")
def health():
    with connect() as db:
        db.execute("SELECT 1 FROM practice LIMIT 1")
    if len(os.getenv("PRACTICE_KEY","")) < 40:
        raise HTTPException(503,"Access not configured")
    return {"status":"ok","database":"connected"}


class Entry(BaseModel):
    label: str = Field(min_length=1, max_length=100)


@app.get("/view", dependencies=[Depends(owner)])
def view(before: datetime | None = None, marker: uuid.UUID | None = None):
    if (before is None) != (marker is None) or (before and not before.tzinfo):
        raise HTTPException(422, "Use both cursor values from the previous page")
    predicate = " WHERE (created,id) < (%s,%s)" if marker else ""
    params = (before, marker) if marker else ()
    with connect() as db:
        rows = db.execute("SELECT id,label,created FROM practice" + predicate +
                          " ORDER BY created DESC,id DESC LIMIT 101", params).fetchall()
    cursor = {"marker": rows[99][0], "before": rows[99][2]} if len(rows) > 100 else None
    return {"items": [{"id": row[0], "label": row[1]} for row in rows[:100]], "next": cursor}


@app.post("/entries", dependencies=[Depends(owner)], status_code=201)
def add(entry: Entry):
    if not entry.label.strip():
        raise HTTPException(422,"Enter a label")
    with connect() as db:
        row = db.execute("INSERT INTO practice(id,label) VALUES (%s,%s) RETURNING id",
                         (uuid.uuid4(),entry.label.strip())).fetchone()
    return {"id":str(row[0])}


@app.delete("/entries/{entry_id}", dependencies=[Depends(owner)])
def remove(entry_id: uuid.UUID):
    with connect() as db:
        if not db.execute("DELETE FROM practice WHERE id=%s RETURNING id",(entry_id,)).fetchone():
            raise HTTPException(404,"Entry not found")
    return {"deleted":True}
