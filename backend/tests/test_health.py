"""Basic API smoke tests (no external services required).

Run from the repository root:

    .\\backend\\venv\\Scripts\\python.exe -m unittest discover -s backend\\tests -t backend -v

The embedded Qdrant store allows only one process at a time, so these
tests point QDRANT_PATH at an isolated temp folder (set before the app
is imported) — they can run while the dev server is up.
"""

import os
import tempfile
import unittest

os.environ.setdefault(
    "QDRANT_PATH",
    os.path.join(tempfile.gettempdir(), "repomind-test-vector-db"),
)

from fastapi.testclient import TestClient

from app.main import app


class HealthTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_root_ok(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])

    def test_health_ok(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertTrue(body["success"])
        self.assertEqual(body["status"], "ok")


if __name__ == "__main__":
    unittest.main()
