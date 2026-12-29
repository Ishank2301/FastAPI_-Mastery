import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
import main


class ApiTests(unittest.TestCase):
    def test_routes(self):
        client = TestClient(main.app)
        self.assertEqual(client.get("/").status_code, 200)
        self.assertIn("message", client.get("/about").json())
        self.assertEqual(client.get("/view").json(), main.load_data())
        self.assertEqual(sum(r.path == "/view" for r in main.app.routes), 1)
        with patch.object(main, "DATA", Path("nonexistent.json")):
            self.assertEqual(client.get("/view").status_code, 503)
