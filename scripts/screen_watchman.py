#!/usr/bin/env python3
"""Screen the four synthetic demo cases against private Watchman.

PEP stays off. Queries are name plus type. A score at or above 0.80 stays
pending human review. Nothing is frozen, filed, or sent.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CASES = ROOT / "data" / "synthetic-cases.json"
DEFAULT_DISPOSITIONS = ROOT / "data" / "demo-dispositions.json"
DEFAULT_OUT = ROOT / "artifacts" / "watchman-screening-log.json"
REQUIRED_LISTS = ("us_ofac", "eu_csl", "uk_csl", "un_csl")
CONTROL_QUERY = {
    "type": "person",
    "name": "Dmitry Khoroshev",
    "gov_passport": "RU:2018278055",
    "minMatch": "0.80",
    "limit": "1",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def request_json(base_url: str, path: str, params: dict[str, str] | None = None) -> Any:
    query = f"?{urllib.parse.urlencode(params)}" if params else ""
    url = f"{base_url.rstrip('/')}{path}{query}"
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{url} failed: HTTP {exc.code} {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"{url} failed: {exc.reason}") from exc


def wait_for_lists(base_url: str, timeout_s: int) -> dict[str, Any]:
    deadline = time.time() + timeout_s
    last_error = "Watchman did not answer"
    while time.time() < deadline:
        try:
            info = request_json(base_url, "/v2/listinfo")
            lists = info.get("lists") or {}
            if all(int(lists.get(name) or 0) > 0 for name in REQUIRED_LISTS):
                return info
            last_error = f"lists not ready: {lists}"
        except RuntimeError as exc:
            last_error = str(exc)
        time.sleep(2)
    raise RuntimeError(f"Watchman lists not ready after {timeout_s}s: {last_error}")


def assert_pep_off(listinfo: dict[str, Any]) -> None:
    lists = listinfo.get("lists") or {}
    pep_lists = [name for name in lists if "opensanctions" in name.lower() or "pep" in name.lower()]
    if pep_lists:
        raise RuntimeError(f"PEP lists are loaded, expected PEP off: {pep_lists}")


def top_entity(payload: dict[str, Any]) -> dict[str, Any] | None:
    entities = payload.get("entities") or []
    if not entities:
        return None
    return max(entities, key=lambda row: float(row.get("match") or 0))


def search(base_url: str, params: dict[str, str]) -> dict[str, Any]:
    return request_json(base_url, "/v2/search", params)


def screen_party(base_url: str, case_id: str, party: dict[str, Any], line: float) -> dict[str, Any]:
    queried_at = utc_now()
    nearest_params = {
        "type": party["type"],
        "name": party["name"],
        "minMatch": "0",
        "limit": "5",
    }
    hit_params = {
        "type": party["type"],
        "name": party["name"],
        "minMatch": f"{line:.2f}",
        "limit": "10",
    }
    nearest_payload = search(base_url, nearest_params)
    hit_payload = search(base_url, hit_params)
    nearest = top_entity(nearest_payload)
    hits = hit_payload.get("entities") or []
    top_score = float(nearest.get("match") or 0) if nearest else 0.0
    return {
        "caseId": case_id,
        "partyId": party["partyId"],
        "role": party["role"],
        "query": {
            "type": party["type"],
            "name": party["name"],
            "fields": "name+type only; no date of birth or government ID",
        },
        "queriedAt": queried_at,
        "topScore": round(top_score, 3),
        "nearestListedRow": nearest.get("name") if nearest else None,
        "nearestList": nearest.get("sourceList") if nearest else None,
        "nearestSourceId": nearest.get("sourceID") if nearest else None,
        "hitsAtLine": len(hits),
        "hitRows": [
            {
                "name": row.get("name"),
                "match": row.get("match"),
                "sourceList": row.get("sourceList"),
                "sourceID": row.get("sourceID"),
            }
            for row in hits
        ],
        "needsHumanReview": len(hits) > 0 or top_score >= line,
    }


def apply_dispositions(
    cases: list[dict[str, Any]],
    queries: list[dict[str, Any]],
    dispositions: dict[str, Any],
) -> list[dict[str, Any]]:
    by_case = {row["caseId"]: row for row in dispositions.get("cases") or []}
    results = []
    for case in cases:
        case_id = case["caseId"]
        case_queries = [row for row in queries if row["caseId"] == case_id]
        needs_review = any(row["needsHumanReview"] for row in case_queries)
        recorded = by_case.get(case_id)
        if needs_review:
            results.append(
                {
                    "caseId": case_id,
                    "disposition": "pending_human_review",
                    "reason": "At least one query scored at or above the 0.80 line.",
                    "analyst": None,
                    "officer": None,
                    "freeze": "none",
                    "filing": "none",
                    "scripted": False,
                }
            )
            continue
        if not recorded:
            results.append(
                {
                    "caseId": case_id,
                    "disposition": "pending_human_review",
                    "reason": "No recorded disposition for this case.",
                    "analyst": None,
                    "officer": None,
                    "freeze": "none",
                    "filing": "none",
                    "scripted": False,
                }
            )
            continue
        if recorded.get("disposition") == "clear" and needs_review:
            raise RuntimeError(f"{case_id} cannot be cleared while a hit is open")
        results.append(
            {
                "caseId": case_id,
                "disposition": recorded["disposition"],
                "reason": recorded["reason"],
                "analyst": recorded.get("analyst"),
                "officer": recorded.get("officer"),
                "freeze": recorded.get("freeze", "none"),
                "filing": recorded.get("filing", "none"),
                "scripted": True,
            }
        )
    return results


def run_hash(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8084")
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--dispositions", type=Path, default=DEFAULT_DISPOSITIONS)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--timeout", type=int, default=180)
    args = parser.parse_args()

    if not args.base_url.startswith("http://127.0.0.1") and not args.base_url.startswith(
        "http://localhost"
    ):
        print("Watchman must be reached on localhost for this demo.", file=sys.stderr)
        return 2

    cases_doc = load_json(args.cases)
    dispositions = load_json(args.dispositions)
    line = float(cases_doc.get("screeningLine") or 0.8)
    if cases_doc.get("pep") is not False:
        print("Case file must keep PEP off.", file=sys.stderr)
        return 2

    listinfo = wait_for_lists(args.base_url, args.timeout)
    assert_pep_off(listinfo)

    control_started = utc_now()
    control_payload = search(args.base_url, CONTROL_QUERY)
    control_hit = top_entity(control_payload)
    if not control_hit or float(control_hit.get("match") or 0) < 0.99:
        print("Control query failed: expected OFAC SDN 48603 at score 1.0", file=sys.stderr)
        print(json.dumps(control_payload, indent=2), file=sys.stderr)
        return 1

    queries: list[dict[str, Any]] = []
    for case in cases_doc["cases"]:
        for party in case["parties"]:
            queries.append(screen_party(args.base_url, case["caseId"], party, line))

    case_dispositions = apply_dispositions(cases_doc["cases"], queries, dispositions)
    hits = sum(row["hitsAtLine"] for row in queries)
    log = {
        "title": "Private Watchman screening log",
        "internalOnly": True,
        "synthetic": True,
        "pep": False,
        "paidCreditsUsed": 0,
        "freeze": "none",
        "filing": "none",
        "outreach": "none",
        "engine": {
            "name": "Moov Watchman",
            "image": "moov/watchman:v1.7.1-slim",
            "bind": "127.0.0.1:8084",
            "version": listinfo.get("version"),
        },
        "screeningLine": line,
        "runStartedAt": control_started,
        "runFinishedAt": utc_now(),
        "listinfo": {
            "lists": {name: listinfo.get("lists", {}).get(name) for name in REQUIRED_LISTS},
            "listHashes": {
                name: (listinfo.get("listHashes") or {}).get(name) for name in REQUIRED_LISTS
            },
            "startedAt": listinfo.get("startedAt"),
            "endedAt": listinfo.get("endedAt"),
            "version": listinfo.get("version"),
        },
        "controlQuery": {
            "note": "Health check from the Watchman docs. Not a demo customer.",
            "query": CONTROL_QUERY,
            "queriedAt": control_started,
            "name": control_hit.get("name"),
            "match": control_hit.get("match"),
            "sourceList": control_hit.get("sourceList"),
            "sourceID": control_hit.get("sourceID"),
        },
        "queries": queries,
        "dispositions": case_dispositions,
        "summary": {
            "cases": len(cases_doc["cases"]),
            "queries": len(queries),
            "hitsAtLine": hits,
            "pendingHumanReview": sum(
                1 for row in case_dispositions if row["disposition"] == "pending_human_review"
            ),
            "cleared": sum(1 for row in case_dispositions if row["disposition"] == "clear"),
        },
        "limits": [
            "Name-only queries. No synthetic date of birth or government ID was sent.",
            "0.80 can miss a true match.",
            "PEP screening is still uncovered.",
            "Dispositions in this log are demo-scripted unless a hit forced pending_human_review.",
        ],
    }
    log["runHash"] = run_hash({k: v for k, v in log.items() if k != "runHash"})

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as handle:
        json.dump(log, handle, indent=2)
        handle.write("\n")

    print(f"Wrote {args.out}")
    print(
        f"cases={log['summary']['cases']} queries={log['summary']['queries']} "
        f"hits={log['summary']['hitsAtLine']} pep=off credits=0"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
