import os
import unittest

from lib.kyc import idv_partner_status, pep_screen, watchman_status


class KycTests(unittest.TestCase):
    def test_pep_blocked_without_key(self):
        os.environ.pop("OPENSANCTIONS_API_KEY", None)
        result = pep_screen("Marisol Quintero Demo")
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["creditsUsed"], 0)

    def test_idv_is_partner_not_built(self):
        status = idv_partner_status()
        self.assertFalse(status["builtInIdv"])
        self.assertEqual(status["didit"]["status"], "not_connected")
        self.assertEqual(status["seon"]["status"], "not_connected")

    def test_watchman_local_lists(self):
        status = watchman_status()
        if not status.get("ok"):
            self.skipTest("Watchman is not running")
        self.assertGreater(status["lists"].get("us_ofac", 0), 0)
        self.assertFalse(status["pepLoaded"])


if __name__ == "__main__":
    unittest.main()
