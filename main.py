"""Local practice API. Never expose the data file on a public host."""
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException

app = FastAPI(title="FastAPI practice")
DATA = Path(__file__).with_name("patients.json")


def load_data():
    try:
        return json.loads(DATA.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise HTTPException(503, "Data unavailable") from exc


@app.get("/")
def hello():
    return {"message": "Hello World"}


@app.get("/about")
def about():
    return {"message": "A local FastAPI practice app"}


@app.get("/view")
def view():
    return load_data()
