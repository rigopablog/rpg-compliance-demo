import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG_PATH = ROOT / "results" / "screening-log.json"


@unittest.skipUnless(LOG_PATH.exists(), "screening log missing; run scripts/run.sh")
class ScreeningLogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.log = json.loads(LOG_PATH.read_text(encoding="utf-8"))

    def test_engine_and_lists(self):
        self.assertEqual(self.log["engine"]["version"], "v1.7.1")
        self.assertFalse(self.log["engine"]["pep"])
        self.assertEqual(self.log["engine"]["paidCredits"], 0)
        self.assertEqual(
            set(self.log["lists"]["counts"]),
            {"us_ofac", "eu_csl", "uk_csl", "un_csl"},
        )

    def test_control_query(self):
        control = self.log["control"]
        self.assertEqual(control["sourceID"], "48603")
        self.assertEqual(control["sourceList"], "us_ofac")
        self.assertGreaterEqual(float(control["match"]), 0.999)

    def test_four_cases_eleven_queries_no_hits(self):
        self.assertEqual(self.log["totals"]["cases"], 4)
        self.assertEqual(self.log["totals"]["queries"], 11)
        self.assertEqual(self.log["totals"]["hitsAtMinMatch"], 0)
        self.assertEqual(self.log["totals"]["freezes"], 0)
        self.assertEqual(self.log["totals"]["filings"], 0)
        self.assertEqual(self.log["totals"]["outreach"], 0)

    def test_dispositions_are_demo_fixtures(self):
        for case in self.log["cases"]:
            disp = case["disposition"]
            self.assertEqual(disp["source"], "demo_role_fixture")
            self.assertEqual(disp["freeze"], "none")
            self.assertEqual(disp["filing"], "none")
            self.assertEqual(disp["sanctions"], "clear_below_line")
            for query in case["queries"]:
                self.assertTrue(query["query"]["name"].endswith(" Demo"))
                self.assertLess(query["topScore"], 0.80)
                self.assertEqual(query["hitsAtMinMatch"], 0)


if __name__ == "__main__":
    unittest.main()
