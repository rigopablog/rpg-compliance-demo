#!/usr/bin/env python3
"""Screen the four synthetic demo cases against private Watchman.

Logs list hashes, query, score, and a demo-role disposition.
PEP stays off. No freeze, filing, or outreach.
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
DEFAULT_BASE = "http://127.0.0.1:8084"
MIN_MATCH = 0.80
ALLOWED_LISTS = {"us_ofac", "eu_csl", "uk_csl", "un_csl"}
BLOCKED_LIST_MARKERS = ("pep", "opensanctions")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_cases() -> dict[str, Any]:
    with CASES_PATH.open(encoding="utf-8") as handle:
        return json.load(handle)


def get_json(base: str, path: str, params: dict[str, str] | None = None) -> Any:
    url = base.rstrip("/") + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise SystemExit(f"Watchman request failed: {url} ({exc})") from exc


def search(base: str, query: dict[str, str]) -> dict[str, Any]:
    return get_json(base, "/v2/search", query)


def top_entity(payload: dict[str, Any]) -> dict[str, Any] | None:
    entities = payload.get("entities") or []
    if not entities:
        return None
    return entities[0]


def assert_private_lists(listinfo: dict[str, Any]) -> None:
    lists = listinfo.get("lists") or {}
    names = {name.lower() for name in lists}
    unexpected = names - ALLOWED_LISTS
    if unexpected:
        raise SystemExit(f"Unexpected lists loaded: {sorted(unexpected)}")
    missing = ALLOWED_LISTS - names
    if missing:
        raise SystemExit(f"Required lists missing: {sorted(missing)}")
    for name in names:
        if any(marker in name for marker in BLOCKED_LIST_MARKERS):
            raise SystemExit(f"PEP or OpenSanctions list loaded: {name}")
    if os.environ.get("OPENSANCTIONS_API_KEY"):
        raise SystemExit("OPENSANCTIONS_API_KEY is set. PEP must stay off for this demo.")


def screen_query(base: str, party: dict[str, str]) -> dict[str, Any]:
    nearest_params = {
        "type": party["type"],
        "name": party["name"],
        "minMatch": "0",
        "limit": "1",
    }
    hit_params = {
        "type": party["type"],
        "name": party["name"],
        "minMatch": f"{MIN_MATCH:.2f}",
        "limit": "10",
    }
    queried_at = utc_now()
    nearest_payload = search(base, nearest_params)
    hit_payload = search(base, hit_params)
    nearest = top_entity(nearest_payload)
    hits = hit_payload.get("entities") or []
    score = float(nearest["match"]) if nearest and nearest.get("match") is not None else 0.0
    return {
        "partyId": party["id"],
        "role": party["role"],
        "queriedAt": queried_at,
        "query": {
            "type": party["type"],
            "name": party["name"],
        },
        "topScore": round(score, 6),
        "nearestName": nearest.get("name") if nearest else None,
        "nearestList": nearest.get("sourceList") if nearest else None,
        "nearestSourceID": nearest.get("sourceID") if nearest else None,
        "hitsAtMinMatch": len(hits),
        "minMatch": MIN_MATCH,
    }


def disposition_for(case: dict[str, Any], queries: list[dict[str, Any]]) -> dict[str, Any]:
    fixture = case["dispositionFixture"]
    hits = sum(item["hitsAtMinMatch"] for item in queries)
    if hits:
        sanctions = "review_required"
        note = "One or more queries scored at or above 0.80. A person must review. No auto-freeze."
    else:
        sanctions = fixture["sanctions"]
        note = fixture["note"]
    return {
        "analyst": fixture["analyst"],
        "officer": fixture["officer"],
        "sanctions": sanctions,
        "freeze": "none",
        "filing": "none",
        "source": "demo_role_fixture",
        "note": note,
        "hitsAtMinMatch": hits,
    }


def write_markdown(log: dict[str, Any], path: Path) -> None:
    lines = [
        "# Watchman screening log",
        "",
        "Internal demo run. Synthetic names only. PEP off. No freeze, filing, or outreach.",
        "",
        f"- Run at: {log['runAt']}",
        f"- Engine: {log['engine']['image']} ({log['engine']['version']})",
        f"- Bind: {log['engine']['bind']}",
        f"- Screening line: {log['engine']['minMatch']:.2f}",
        f"- PEP: off",
        f"- Paid credits: 0",
        f"- Run hash: `{log['runHash']}`",
        "",
        "## Lists",
        "",
        "| List | Rows | Hash |",
        "| --- | ---: | --- |",
    ]
    for name, count in sorted(log["lists"]["counts"].items()):
        digest = log["lists"]["hashes"].get(name, "")
        lines.append(f"| `{name}` | {count} | `{digest}` |")
    control = log["control"]
    lines.extend(
        [
            "",
            "## Control query",
            "",
            (
                f"{control['query']['name']} with passport `{control['query']['gov_passport']}` "
                f"scored {control['match']} on {control['sourceList']} {control['sourceID']} "
                f"({control['matchedName']}). Not a demo customer."
            ),
            "",
            "## Synthetic queries",
            "",
            "| Case | Party | Name | Type | Top score | Nearest row | List | Hits at 0.80 |",
            "| --- | --- | --- | --- | ---: | --- | --- | ---: |",
        ]
    )
    for case in log["cases"]:
        for query in case["queries"]:
            nearest = query["nearestName"] or "No row returned"
            source = query["nearestList"] or "—"
            lines.append(
                "| {case} | {party} | {name} | {typ} | {score:.3f} | {nearest} | {source} | {hits} |".format(
                    case=case["id"],
                    party=query["partyId"],
                    name=query["query"]["name"],
                    typ=query["query"]["type"],
                    score=query["topScore"],
                    nearest=nearest,
                    source=source,
                    hits=query["hitsAtMinMatch"],
                )
            )
    lines.extend(
        [
            "",
            "## Human disposition",
            "",
            "Demo-role fixtures only. Rigoberto has not independently re-scored these rows.",
            "",
            "| Case | Analyst | Officer | Sanctions | Freeze | Filing |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for case in log["cases"]:
        disp = case["disposition"]
        lines.append(
            f"| {case['id']} | {disp['analyst']} | {disp['officer']} | {disp['sanctions']} | {disp['freeze']} | {disp['filing']} |"
        )
    lines.extend(
        [
            "",
            "## Limits",
            "",
            "- Queries are name plus type. No synthetic date of birth or government ID was sent.",
            "- A 0.80 line can miss a true match.",
            "- PEP screening is uncovered.",
            "- Dispositions are demo-role fixtures, not a live officer review.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    base = os.environ.get("WATCHMAN_URL", DEFAULT_BASE)
    if "127.0.0.1" not in base and "localhost" not in base:
        raise SystemExit(f"Refusing non-local Watchman URL: {base}")

    spec = load_cases()
    listinfo = get_json(base, "/v2/listinfo")
    assert_private_lists(listinfo)

    control_spec = spec["control"]
    control_payload = search(
        base,
        {
            "type": control_spec["type"],
            "name": control_spec["name"],
            "gov_passport": control_spec["gov_passport"],
            "minMatch": f"{MIN_MATCH:.2f}",
            "limit": "1",
        },
    )
    control_hit = top_entity(control_payload)
    if not control_hit:
        raise SystemExit("Control query returned no hit. Watchman is not ready.")
    if control_hit.get("sourceID") != control_spec["expectedSourceID"]:
        raise SystemExit(
            f"Control sourceID {control_hit.get('sourceID')} != {control_spec['expectedSourceID']}"
        )
    if float(control_hit.get("match") or 0) < 0.999:
        raise SystemExit(f"Control match {control_hit.get('match')} is not 1.0")

    cases_out = []
    query_count = 0
    hit_count = 0
    for case in spec["cases"]:
        queries = [screen_query(base, party) for party in case["parties"]]
        query_count += len(queries)
        hit_count += sum(item["hitsAtMinMatch"] for item in queries)
        cases_out.append(
            {
                "id": case["id"],
                "labelEn": case["labelEn"],
                "expectedPath": case["expectedPath"],
                "queries": queries,
                "disposition": disposition_for(case, queries),
            }
        )

    log = {
        "runAt": utc_now(),
        "disclaimer": spec["disclaimer"],
        "engine": {
            "image": spec["screening"]["engine"],
            "version": listinfo.get("version"),
            "bind": spec["screening"]["bind"],
            "minMatch": MIN_MATCH,
            "pep": False,
            "paidCredits": 0,
            "listRefreshStartedAt": listinfo.get("startedAt"),
            "listRefreshEndedAt": listinfo.get("endedAt"),
        },
        "lists": {
            "counts": listinfo.get("lists") or {},
            "hashes": listinfo.get("listHashes") or {},
        },
        "control": {
            "id": control_spec["id"],
            "query": {
                "type": control_spec["type"],
                "name": control_spec["name"],
                "gov_passport": control_spec["gov_passport"],
            },
            "matchedName": control_hit.get("name"),
            "match": control_hit.get("match"),
            "sourceList": control_hit.get("sourceList"),
            "sourceID": control_hit.get("sourceID"),
        },
        "cases": cases_out,
        "totals": {
            "cases": len(cases_out),
            "queries": query_count,
            "hitsAtMinMatch": hit_count,
            "freezes": 0,
            "filings": 0,
            "outreach": 0,
        },
    }
    canonical = json.dumps(log, sort_keys=True, separators=(",", ":")).encode("utf-8")
    log["runHash"] = hashlib.sha256(canonical).hexdigest()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = RESULTS_DIR / "screening-log.json"
    md_path = RESULTS_DIR / "screening-log.md"
    json_path.write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")
    write_markdown(log, md_path)
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(
        f"cases={log['totals']['cases']} queries={log['totals']['queries']} "
        f"hits={log['totals']['hitsAtMinMatch']} control={log['control']['match']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
