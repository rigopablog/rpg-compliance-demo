import json
import os
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
import sys

sys.path.insert(0, str(ROOT / "scripts"))
import screen_pep  # noqa: E402

CASES = json.loads((ROOT / "cases" / "synthetic-cases.json").read_text(encoding="utf-8"))
LOG_JSON = ROOT / "results" / "pep-log.json"
LOG_MD = ROOT / "results" / "pep-log.md"


class FakeMatchHandler(BaseHTTPRequestHandler):
    last_auth = None
    last_path = None
    last_body = None

    def do_POST(self):  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        FakeMatchHandler.last_auth = self.headers.get("Authorization")
        FakeMatchHandler.last_path = self.path
        FakeMatchHandler.last_body = json.loads(body.decode("utf-8"))
        query_id = next(iter(FakeMatchHandler.last_body["queries"]))
        payload = {
            "responses": {
                query_id: {
                    "results": [
                        {
                            "id": "NK-demo",
                            "caption": "Synthetic Non-Match",
                            "score": 0.41,
                            "match": False,
                            "properties": {"topics": ["role.pep"]},
                        }
                    ]
                }
            }
        }
        encoded = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format, *args):  # noqa: A003
        return


class PepScreeningTests(unittest.TestCase):
    def tearDown(self):
        os.environ.pop("OPENSANCTIONS_API_KEY", None)
        os.environ.pop("OPENSANCTIONS_API_URL", None)

    def test_unique_parties_drop_duplicate_counterparty_schema(self):
        parties = screen_pep.unique_parties(CASES)
        self.assertEqual(len(parties), 10)
        names = [party["name"] for party in parties]
        self.assertTrue(all(name.endswith(" Demo") for name in names))

    def test_missing_key_writes_blocked_log_and_spends_nothing(self):
        os.environ.pop("OPENSANCTIONS_API_KEY", None)
        rc = screen_pep.main()
        self.assertEqual(rc, 0)
        log = json.loads(LOG_JSON.read_text(encoding="utf-8"))
        self.assertEqual(log["status"], "blocked")
        self.assertFalse(log["engine"]["keyPresent"])
        self.assertEqual(log["totals"]["paidCredits"], 0)
        self.assertEqual(log["totals"]["queries"], 0)
        dumped = LOG_JSON.read_text(encoding="utf-8") + LOG_MD.read_text(encoding="utf-8")
        self.assertNotIn("ApiKey ", dumped)
        self.assertNotIn("OPENSANCTIONS_API_KEY=", dumped)

    def test_mock_live_screen_logs_credits_and_hides_key(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), FakeMatchHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            os.environ["OPENSANCTIONS_API_KEY"] = "test-key-must-not-leak"
            os.environ["OPENSANCTIONS_API_URL"] = f"http://127.0.0.1:{server.server_address[1]}"
            rc = screen_pep.main()
            self.assertEqual(rc, 0)
            log = json.loads(LOG_JSON.read_text(encoding="utf-8"))
            self.assertEqual(log["status"], "screened")
            self.assertEqual(log["totals"]["queries"], 10)
            self.assertEqual(log["totals"]["paidCredits"], 10)
            self.assertEqual(log["totals"]["matchesAtThreshold"], 0)
            self.assertEqual(FakeMatchHandler.last_auth, "ApiKey test-key-must-not-leak")
            self.assertIn("topics=role.pep", FakeMatchHandler.last_path)
            self.assertIn("topics=role.rca", FakeMatchHandler.last_path)
            dumped = LOG_JSON.read_text(encoding="utf-8") + LOG_MD.read_text(encoding="utf-8")
            self.assertNotIn("test-key-must-not-leak", dumped)
        finally:
            server.shutdown()
            server.server_close()

    def test_script_never_prints_the_key(self):
        source = (ROOT / "scripts" / "screen_pep.py").read_text(encoding="utf-8")
        self.assertNotIn("print(api_key", source)
        self.assertIn('KEY_ENV = "OPENSANCTIONS_API_KEY"', source)


if __name__ == "__main__":
    unittest.main()
