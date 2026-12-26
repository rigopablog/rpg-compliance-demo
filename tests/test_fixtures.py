import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "cases" / "synthetic-cases.json").read_text(encoding="utf-8"))


class FixtureTests(unittest.TestCase):
    def test_four_synthetic_cases(self):
        ids = [case["id"] for case in CASES["cases"]]
        self.assertEqual(
            ids,
            ["CASE-STR-001", "CASE-MIN-002", "CASE-FUN-003", "CASE-CASH-004"],
        )

    def test_names_are_marked_demo(self):
        for case in CASES["cases"]:
            for party in case["parties"]:
                self.assertTrue(party["name"].endswith(" Demo"), party["name"])

    def test_pep_stays_off(self):
        self.assertFalse(CASES["screening"]["pep"])
        self.assertEqual(
            CASES["screening"]["lists"],
            ["us_ofac", "eu_csl", "uk_csl", "un_csl"],
        )

    def test_no_freeze_or_filing_in_fixtures(self):
        for case in CASES["cases"]:
            fixture = case["dispositionFixture"]
            self.assertEqual(fixture["freeze"], "none")
            self.assertEqual(fixture["filing"], "none")

    def test_eleven_screening_queries(self):
        count = sum(len(case["parties"]) for case in CASES["cases"])
        self.assertEqual(count, 11)

    def test_compose_binds_localhost_and_pins_image(self):
        text = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
        self.assertIn("moov/watchman:v1.7.1-slim", text)
        self.assertIn("127.0.0.1:8084:8084", text)
        self.assertIn("INCLUDED_LISTS: us_ofac,eu_csl,uk_csl,un_csl", text)
        self.assertIn("network_mode: bridge", text)
        self.assertNotIn("OPENSANCTIONS", text)


if __name__ == "__main__":
    unittest.main()
