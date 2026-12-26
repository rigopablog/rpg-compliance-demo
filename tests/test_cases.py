import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CaseTests(unittest.TestCase):
    def test_four_cases_keep_main_ids_and_human_path(self):
        cases = json.loads((ROOT / "demo" / "cases.json").read_text(encoding="utf-8"))
        ids = [case["id"] for case in cases]
        self.assertEqual(ids, ["CASE-STR-001", "CASE-MIN-002", "CASE-FUN-003", "CASE-CASH-004"])
        self.assertEqual(cases[0]["amounts"], [9800, 9700, 9900])
        for case in cases:
            self.assertIn("fraudScore", case)
            self.assertTrue(case["indicators"])
            self.assertTrue(case["facts"])
            self.assertIn("oficial", case["draftEs"].lower())
            self.assertIn("decide", case["draftEs"].lower())


if __name__ == "__main__":
    unittest.main()
