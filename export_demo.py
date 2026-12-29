"""Export public response fixtures without reading the local data file."""
import json
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import main

OUT = Path(__file__).resolve().parent / "demo" / "examples"
OUT.mkdir(exist_ok=True)
SAMPLE = {"example-01": {"name": "Synthetic example", "age": 35}}


def save(name, response, expected):
    assert response.status_code == expected
    data = {"status": expected, "body": response.json()}
    (OUT / f"{name}.json").write_text(json.dumps(data, indent=2), encoding="utf8")


if __name__ == "__main__":
    with TestClient(main.app) as client:
        save("home", client.get("/"), 200)
        save("about", client.get("/about"), 200)
        with patch.object(main, "load_data", return_value=SAMPLE):
            save("view", client.get("/view"), 200)
        with patch.object(main, "DATA") as file:
            file.read_text.side_effect = FileNotFoundError()
            save("offline", client.get("/view"), 503)
        (OUT / "openapi.json").write_text(json.dumps(main.app.openapi(), indent=2), encoding="utf8")
