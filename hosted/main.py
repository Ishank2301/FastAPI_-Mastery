"""Single-owner practice API backed by an empty, private PostgreSQL table."""
import os
import secrets
import uuid
from pathlib import Path
import psycopg
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

app = FastAPI(title="FastAPI practice")
ROOT = Path(__file__).resolve().parent


def connect():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=10, prepare_threshold=None)


def owner(authorization: str = Header(default="")):
    token = os.getenv("PRACTICE_KEY", "")
    if len(token) < 40:
        raise HTTPException(503, "Access not configured")
    if not secrets.compare_digest(authorization.encode(), ("Bearer " + token).encode()):
        raise HTTPException(401, "Private API")


@app.on_event("startup")
def setup():
    with connect() as db:
        db.execute("SELECT pg_advisory_xact_lock(735810)")
        db.execute("""CREATE TABLE IF NOT EXISTS practice (
                   id uuid PRIMARY KEY, label text NOT NULL, created timestamptz DEFAULT now())""")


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
def view():
    with connect() as db:
        return [{"id": str(row[0]), "label":row[1]} for row in db.execute(
            "SELECT id,label FROM practice ORDER BY created DESC LIMIT 100")]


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
