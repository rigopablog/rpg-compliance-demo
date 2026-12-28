#!/usr/bin/env python3
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DemoInputTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cases = json.loads((ROOT / "data" / "synthetic-cases.json").read_text())
        self.dispositions = json.loads((ROOT / "data" / "demo-dispositions.json").read_text())
        self.compose = (ROOT / "docker-compose.yml").read_text()

    def test_four_synthetic_cases(self) -> None:
        case_ids = [case["caseId"] for case in self.cases["cases"]]
        self.assertEqual(
            case_ids,
            ["CASE-STR-001", "CASE-MIN-002", "CASE-FUN-003", "CASE-CASH-004"],
        )

    def test_names_are_marked_demo(self) -> None:
        for case in self.cases["cases"]:
            for party in case["parties"]:
                self.assertTrue(party["name"].endswith(" Demo"), party["name"])

    def test_pep_stays_off(self) -> None:
        self.assertIs(self.cases["pep"], False)
        self.assertEqual(self.cases["lists"], ["us_ofac", "eu_csl", "uk_csl", "un_csl"])
        self.assertNotIn("opensanctions", self.compose.lower())
        self.assertNotIn("OPENSANCTIONS", self.compose)
        self.assertIn("INCLUDED_LISTS: us_ofac,eu_csl,uk_csl,un_csl", self.compose)
        self.assertIn("INITIAL_DATA_DIRECTORY: /data/lists", self.compose)
        self.assertIn('DATA_REFRESH_INTERVAL: "off"', self.compose)

    def test_watchman_binds_localhost(self) -> None:
        self.assertIn("127.0.0.1:8084:8084", self.compose)
        self.assertIn("127.0.0.1:9094:9094", self.compose)
        self.assertIn("moov/watchman:v1.7.1-slim", self.compose)

    def test_every_case_has_a_disposition_stub(self) -> None:
        case_ids = {case["caseId"] for case in self.cases["cases"]}
        recorded = {row["caseId"] for row in self.dispositions["cases"]}
        self.assertEqual(case_ids, recorded)
        for row in self.dispositions["cases"]:
            self.assertEqual(row["freeze"], "none")
            self.assertEqual(row["filing"], "none")


if __name__ == "__main__":
    unittest.main()
