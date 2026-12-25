#!/usr/bin/env python3
"""PEP screen the four synthetic demo cases against OpenSanctions.

The API key is read from OPENSANCTIONS_API_KEY only. The key is never
written to the log. If the key is missing, the run is recorded as blocked
and zero credits are used. No freeze, filing, or outreach.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CASES_PATH = ROOT / "cases" / "synthetic-cases.json"
RESULTS_DIR = ROOT / "results"
DEFAULT_BASE = "https://api.opensanctions.org"
MATCH_PATH = "/match/default"
TOPICS = ("role.pep", "role.rca")
THRESHOLD = 0.80
KEY_ENV = "OPENSANCTIONS_API_KEY"


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_cases() -> dict[str, Any]:
    with CASES_PATH.open(encoding="utf-8") as handle:
        return json.load(handle)


def schema_for(party_type: str) -> str:
    if party_type == "person":
        return "Person"
    if party_type in {"business", "organization", "company"}:
        return "Company"
    return "LegalEntity"


def unique_parties(spec: dict[str, Any]) -> list[dict[str, str]]:
    seen: set[tuple[str, str]] = set()
    parties: list[dict[str, str]] = []
    for case in spec["cases"]:
        for party in case["parties"]:
            key = (party["id"], party["name"])
            if key in seen:
                continue
            seen.add(key)
            parties.append(
                {
                    "id": party["id"],
                    "caseId": case["id"],
                    "role": party["role"],
                    "type": party["type"],
                    "name": party["name"],
                }
            )
    return parties


def match_url(base: str) -> str:
    query = urllib.parse.urlencode(
        [("topics", topic) for topic in TOPICS]
        + [("threshold", f"{THRESHOLD:.2f}"), ("limit", "5")]
    )
    return base.rstrip("/") + MATCH_PATH + "?" + query


def post_match(base: str, api_key: str, party: dict[str, str]) -> dict[str, Any]:
    payload = {
        "queries": {
            party["id"]: {
                "schema": schema_for(party["type"]),
                "properties": {"name": [party["name"]]},
            }
        }
    }
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        match_url(base),
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"ApiKey {api_key}",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        raise SystemExit(f"OpenSanctions HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"OpenSanctions request failed: {exc}") from exc


def top_result(payload: dict[str, Any], query_id: str) -> dict[str, Any] | None:
    responses = payload.get("responses") or {}
    block = responses.get(query_id) or {}
    results = block.get("results") or []
    if not results:
        return None
    return results[0]


def screen_party(base: str, api_key: str, party: dict[str, str]) -> dict[str, Any]:
    queried_at = utc_now()
    payload = post_match(base, api_key, party)
    nearest = top_result(payload, party["id"])
    score = float(nearest["score"]) if nearest and nearest.get("score") is not None else 0.0
    topics = []
    if nearest:
        topics = list((nearest.get("properties") or {}).get("topics") or [])
    matched = bool(nearest and nearest.get("match") and score >= THRESHOLD)
    return {
        "partyId": party["id"],
        "caseId": party["caseId"],
        "role": party["role"],
        "queriedAt": queried_at,
        "query": {
            "schema": schema_for(party["type"]),
            "name": party["name"],
        },
        "topScore": round(score, 6),
        "nearestCaption": nearest.get("caption") if nearest else None,
        "nearestId": nearest.get("id") if nearest else None,
        "topics": topics,
        "matchAtThreshold": matched,
        "threshold": THRESHOLD,
        "credits": 1,
    }


def blocked_log(spec: dict[str, Any], reason: str) -> dict[str, Any]:
    parties = unique_parties(spec)
    return {
        "runAt": utc_now(),
        "status": "blocked",
        "reason": reason,
        "disclaimer": spec["disclaimer"],
        "engine": {
            "provider": "OpenSanctions",
            "endpoint": MATCH_PATH,
            "topics": list(TOPICS),
            "threshold": THRESHOLD,
            "keySource": KEY_ENV,
            "keyPresent": False,
            "paidCredits": 0,
        },
        "cases": [
            {
                "id": case["id"],
                "labelEn": case["labelEn"],
                "pep": "not_screened",
            }
            for case in spec["cases"]
        ],
        "queries": [],
        "totals": {
            "cases": len(spec["cases"]),
            "uniqueParties": len(parties),
            "queries": 0,
            "matchesAtThreshold": 0,
            "paidCredits": 0,
            "freezes": 0,
            "filings": 0,
            "outreach": 0,
        },
        "limits": [
            "Live PEP screen needs OPENSANCTIONS_API_KEY in the vault or environment.",
            "Do not paste the key into Slack, chat, or the repository.",
            "Queries would be name-only synthetic Demo parties.",
            "A PEP match is not a freeze or a filing.",
        ],
    }


def live_log(spec: dict[str, Any], rows: list[dict[str, Any]]) -> dict[str, Any]:
    matches = sum(1 for row in rows if row["matchAtThreshold"])
    credits = sum(row["credits"] for row in rows)
    return {
        "runAt": utc_now(),
        "status": "screened",
        "reason": "OpenSanctions match API with PEP and RCA topics.",
        "disclaimer": spec["disclaimer"],
        "engine": {
            "provider": "OpenSanctions",
            "endpoint": MATCH_PATH,
            "topics": list(TOPICS),
            "threshold": THRESHOLD,
            "keySource": KEY_ENV,
            "keyPresent": True,
            "paidCredits": credits,
        },
        "queries": rows,
        "totals": {
            "cases": len(spec["cases"]),
            "uniqueParties": len(rows),
            "queries": len(rows),
            "matchesAtThreshold": matches,
            "paidCredits": credits,
            "freezes": 0,
            "filings": 0,
            "outreach": 0,
        },
        "limits": [
            "Queries are name-only. No date of birth or government ID was sent.",
            "OpenSanctions bulk data is CC BY-NC. This run uses the paid API.",
            "A score at or above 0.80 needs a person to review. No auto-freeze.",
            "Dispositions are not recorded here. PEP is a separate step from Watchman.",
        ],
    }


def write_markdown(log: dict[str, Any], path: Path) -> None:
    lines = [
        "# OpenSanctions PEP log",
        "",
        "Internal demo run. Synthetic names only. No freeze, filing, or outreach.",
        "",
        f"- Run at: {log['runAt']}",
        f"- Status: {log['status']}",
        f"- Reason: {log['reason']}",
        f"- Endpoint: `{log['engine']['endpoint']}`",
        f"- Topics: {', '.join(log['engine']['topics'])}",
        f"- Threshold: {log['engine']['threshold']:.2f}",
        f"- Key present: {str(log['engine']['keyPresent']).lower()}",
        f"- Paid credits: {log['engine']['paidCredits']}",
        f"- Run hash: `{log['runHash']}`",
        "",
    ]
    if log["status"] == "blocked":
        lines.extend(
            [
                "## Blocked",
                "",
                "The vault key was not available on this host. No OpenSanctions query was sent.",
                "",
            ]
        )
    else:
        lines.extend(
            [
                "## Synthetic PEP queries",
                "",
                "| Case | Party | Name | Top score | Nearest | Match at 0.80 | Credits |",
                "| --- | --- | --- | ---: | --- | --- | ---: |",
            ]
        )
        for row in log["queries"]:
            nearest = row["nearestCaption"] or "No row returned"
            lines.append(
                "| {case} | {party} | {name} | {score:.3f} | {nearest} | {matched} | {credits} |".format(
                    case=row["caseId"],
                    party=row["partyId"],
                    name=row["query"]["name"],
                    score=row["topScore"],
                    nearest=nearest,
                    matched="yes" if row["matchAtThreshold"] else "no",
                    credits=row["credits"],
                )
            )
        lines.append("")
    lines.extend(["## Limits", ""])
    for item in log["limits"]:
        lines.append(f"- {item}")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def write_log(log: dict[str, Any]) -> None:
    canonical = json.dumps(log, sort_keys=True, separators=(",", ":")).encode("utf-8")
    log["runHash"] = hashlib.sha256(canonical).hexdigest()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = RESULTS_DIR / "pep-log.json"
    md_path = RESULTS_DIR / "pep-log.md"
    json_path.write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")
    write_markdown(log, md_path)
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(
        f"status={log['status']} queries={log['totals']['queries']} "
        f"credits={log['totals']['paidCredits']} matches={log['totals']['matchesAtThreshold']}"
    )


def main() -> int:
    spec = load_cases()
    api_key = os.environ.get(KEY_ENV, "").strip()
    base = os.environ.get("OPENSANCTIONS_API_URL", DEFAULT_BASE).rstrip("/")

    if not api_key:
        write_log(
            blocked_log(
                spec,
                "OPENSANCTIONS_API_KEY is not set. PEP stays off. Credits used: 0.",
            )
        )
        return 0

    if "opensanctions.org" not in base and "127.0.0.1" not in base and "localhost" not in base:
        raise SystemExit(f"Refusing unexpected OpenSanctions URL: {base}")

    rows = [screen_party(base, api_key, party) for party in unique_parties(spec)]
    write_log(live_log(spec, rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
