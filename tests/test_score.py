import unittest

import pandas as pd

from lib.score import confusion, score_ieee, score_paysim


class ScoreTests(unittest.TestCase):
    def test_paysim_flags_high_transfer_and_keeps_label(self):
        frame = pd.DataFrame(
            [
                {
                    "type": "PAYMENT",
                    "amount": 120.0,
                    "nameDest": "M1",
                    "isFraud": 0,
                    "isFlaggedFraud": 0,
                },
                {
                    "type": "TRANSFER",
                    "amount": 450000.0,
                    "nameDest": "C9",
                    "isFraud": 1,
                    "isFlaggedFraud": 1,
                },
            ]
        )
        scored = score_paysim(frame)
        self.assertEqual(list(scored["label"]), ["non-fraud", "fraud"])
        self.assertFalse(bool(scored.loc[0, "predictedFraud"]))
        self.assertTrue(bool(scored.loc[1, "predictedFraud"]))
        self.assertGreater(scored.loc[1, "fraudScore"], scored.loc[0, "fraudScore"])
        self.assertIn("tipo_transfer", scored.loc[1, "indicators"])

    def test_ieee_score_uses_product_and_amount(self):
        frame = pd.DataFrame(
            [
                {
                    "isFraud": 0,
                    "TransactionAmt": 20.0,
                    "ProductCD": "W",
                    "card6": "debit",
                    "P_emaildomain": "gmail.com",
                    "R_emaildomain": None,
                    "C1": 1,
                    "D1": 40,
                },
                {
                    "isFraud": 1,
                    "TransactionAmt": 800.0,
                    "ProductCD": "C",
                    "card6": "credit",
                    "P_emaildomain": "gmail.com",
                    "R_emaildomain": "yahoo.com",
                    "C1": 20,
                    "D1": 0,
                },
            ]
        )
        scored = score_ieee(frame)
        self.assertGreater(scored.loc[1, "fraudScore"], scored.loc[0, "fraudScore"])
        metrics = confusion(scored["label"], scored["predictedFraud"])
        self.assertEqual(metrics["rows"], 2)


if __name__ == "__main__":
    unittest.main()
