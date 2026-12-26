#!/usr/bin/env python3
"""Score public labeled transactions and write measured metrics.

Raw parquet stays outside git. The demo reads the metrics and review queue.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lib.score import (  # noqa: E402
    IEEE_FLAG_AT,
    IEEE_RULE_VERSION,
    PAYSIM_FLAG_AT,
    PAYSIM_RULE_VERSION,
    confusion,
    score_ieee,
    score_paysim,
)

DATA_DIR = Path(os.environ.get("FRAUD_DATA_DIR", "/tmp/fraud-data"))
RESULTS = ROOT / "results"
DATA_OUT = ROOT / "data"


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_paysim() -> pd.DataFrame:
    files = sorted(DATA_DIR.glob("paysim-*.parquet"))
    if not files:
        csv_path = DATA_DIR / "paysim.csv"
        if csv_path.exists():
            return pd.read_csv(csv_path)
        raise SystemExit(f"No PaySim parquet or CSV in {DATA_DIR}")
    return pd.concat([pd.read_parquet(path) for path in files], ignore_index=True)


def load_ieee() -> pd.DataFrame:
    path = DATA_DIR / "ieee-cis.pq"
    if not path.exists():
        raise SystemExit(f"Missing IEEE-CIS parquet: {path}")
    columns = [
        "TransactionID",
        "isFraud",
        "TransactionAmt",
        "ProductCD",
        "card4",
        "card6",
        "P_emaildomain",
        "R_emaildomain",
        "C1",
        "C13",
        "D1",
    ]
    return pd.read_parquet(path, columns=columns)


def review_slice(frame: pd.DataFrame, id_col: str, source: str, limit_fp: int = 250) -> pd.DataFrame:
    fraud = frame.loc[frame["label"].eq("fraud")].copy()
    false_pos = frame.loc[frame["predictedFraud"] & frame["label"].eq("non-fraud")].nlargest(limit_fp, "fraudScore")
    true_neg = frame.loc[~frame["predictedFraud"] & frame["label"].eq("non-fraud")].nsmallest(50, "fraudScore")
    sample = pd.concat([fraud, false_pos, true_neg], ignore_index=True)
    sample["source"] = source
    sample["txId"] = sample[id_col].astype(str)
    keep = ["source", "txId", "label", "predictedFraud", "fraudScore", "indicators", "ruleVersion"]
    extra = [col for col in ["type", "amount", "TransactionAmt", "ProductCD"] if col in sample.columns]
    return sample[keep + extra]


def main() -> int:
    RESULTS.mkdir(parents=True, exist_ok=True)
    DATA_OUT.mkdir(parents=True, exist_ok=True)

    paysim = score_paysim(load_paysim())
    ieee = score_ieee(load_ieee())
    paysim_metrics = confusion(paysim["label"], paysim["predictedFraud"])
    ieee_metrics = confusion(ieee["label"], ieee["predictedFraud"])

    paysim_review = review_slice(paysim, "nameOrig", "paysim")
    ieee_review = review_slice(ieee, "TransactionID", "ieee-cis")
    review = pd.concat([paysim_review, ieee_review], ignore_index=True)
    review_path = DATA_OUT / "review-queue.csv"
    review.to_csv(review_path, index=False)

    metrics = {
        "runAt": utc_now(),
        "disclaimer": "Public labeled datasets. Scores are demo rules, not a production model. Human decides.",
        "clientPilot": "Later scoring of client transactions stays inside client walls. This run used public files only.",
        "paysim": {
            "source": "PaySim via Hugging Face mirror of Kaggle ealaxi/paysim1",
            "citation": "Lopez-Rojas, Elmir, Axelsson. PaySim. EMSS 2016.",
            "license": "CC BY-SA 4.0",
            "ruleVersion": PAYSIM_RULE_VERSION,
            "flagAt": PAYSIM_FLAG_AT,
            "balanceColumnsUsed": False,
            "metrics": paysim_metrics,
            "meanScoreFraud": round(float(paysim.loc[paysim.label.eq("fraud"), "fraudScore"].mean()), 3),
            "meanScoreNonFraud": round(float(paysim.loc[paysim.label.eq("non-fraud"), "fraudScore"].mean()), 3),
        },
        "ieeeCis": {
            "source": "IEEE-CIS Fraud Detection via OpenML dataset 46637",
            "citation": "IEEE-CIS / Vesta. Kaggle IEEE-CIS Fraud Detection, 2019.",
            "ruleVersion": IEEE_RULE_VERSION,
            "flagAt": IEEE_FLAG_AT,
            "metrics": ieee_metrics,
            "meanScoreFraud": round(float(ieee.loc[ieee.label.eq("fraud"), "fraudScore"].mean()), 3),
            "meanScoreNonFraud": round(float(ieee.loc[ieee.label.eq("non-fraud"), "fraudScore"].mean()), 3),
        },
        "reviewQueueRows": int(len(review)),
        "reviewQueuePath": "data/review-queue.csv",
    }
    metrics_path = RESULTS / "fraud-metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"paysim": paysim_metrics, "ieee": ieee_metrics, "reviewRows": len(review)}, indent=2))
    print(f"Wrote {metrics_path}")
    print(f"Wrote {review_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
