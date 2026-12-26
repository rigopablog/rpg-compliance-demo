#!/usr/bin/env python3
"""Print the synthetic queue with score, screening status, and human decision."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
cases = json.loads((ROOT / "demo" / "cases.json").read_text(encoding="utf-8"))
screening_path = ROOT / "results" / "screening-log.json"
screening = {}
if screening_path.exists():
    log = json.loads(screening_path.read_text(encoding="utf-8"))
    screening = {row["caseId"]: row for row in log.get("cases", [])}

for case in cases:
    screen = screening.get(case["id"], {})
    sanctions = screen.get("sanctions") or {}
    score = sanctions.get("topScore")
    screen_txt = "Watchman pending" if score is None else f"Watchman {score}"
    print(
        case["id"],
        case["type"],
        f"fraudScore {case['fraudScore']}",
        screen_txt,
        "human: analyst recommends, officer decides",
        "audit: logged",
    )
