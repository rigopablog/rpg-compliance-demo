#!/usr/bin/env python3
"""Screen the four synthetic demo parties on local Watchman. PEP stays gated."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lib.kyc import idv_partner_status, pep_screen, screen_name, utc_now, watchman_status  # noqa: E402

CASES = json.loads((ROOT / "demo" / "cases.json").read_text(encoding="utf-8"))
RESULTS = ROOT / "results"


def main() -> int:
    status = watchman_status()
    if not status["ok"]:
        raise SystemExit(f"Watchman fail-closed: {status}")

    from lib.kyc import get_json
    import urllib.parse

    payload = get_json(
        "http://127.0.0.1:8084/v2/search?"
        + urllib.parse.urlencode(
            {
                "type": "person",
                "name": "Dmitry Khoroshev",
                "gov_passport": "RU:2018278055",
                "minMatch": "0.80",
                "limit": "1",
            }
        )
    )
    hit = (payload.get("entities") or [None])[0]
    if not hit or float(hit.get("match") or 0) < 0.999 or str(hit.get("sourceID")) != "48603":
        raise SystemExit(f"Control query failed: {hit}")

    screened = []
    hits = 0
    for case in CASES:
        row = screen_name(case["partyName"], case["partyType"])
        hits += int(row.get("hitsAtMinMatch") or 0)
        pep = pep_screen(case["partyName"])
        screened.append(
            {
                "caseId": case["id"],
                "partyName": case["partyName"],
                "sanctions": row,
                "pep": pep,
                "idv": idv_partner_status(),
                "freeze": "none",
                "filing": "none",
            }
        )

    log = {
        "runAt": utc_now(),
        "engine": status,
        "control": {
            "name": hit.get("name"),
            "match": hit.get("match"),
            "sourceID": hit.get("sourceID"),
            "sourceList": hit.get("sourceList"),
        },
        "cases": screened,
        "totals": {
            "cases": len(screened),
            "hitsAtMinMatch": hits,
            "pepCredits": sum(item["pep"].get("creditsUsed", 0) for item in screened),
            "freezes": 0,
            "filings": 0,
        },
        "idv": idv_partner_status(),
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / "screening-log.json"
    path.write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}")
    print(
        f"cases={log['totals']['cases']} hits={hits} pepCredits={log['totals']['pepCredits']} "
        f"control={hit.get('match')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
