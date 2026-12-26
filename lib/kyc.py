"""KYC screening adapters. Watchman is local. PEP and IDV stay gated."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any

WATCHMAN_DEFAULT = "http://127.0.0.1:8084"
MIN_MATCH = 0.80
ALLOWED_LISTS = {"us_ofac", "eu_csl", "uk_csl", "un_csl"}
OPENSANCTIONS_MATCH = "https://api.opensanctions.org/match/default"


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _local_watchman(base: str) -> str:
    if "127.0.0.1" not in base and "localhost" not in base:
        raise RuntimeError(f"Refusing non-local Watchman URL: {base}")
    return base.rstrip("/")


def get_json(url: str, timeout: int = 20) -> Any:
    request = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def watchman_status(base: str | None = None) -> dict[str, Any]:
    url = _local_watchman(base or os.environ.get("WATCHMAN_BASE_URL", WATCHMAN_DEFAULT))
    try:
        info = get_json(url + "/v2/listinfo")
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return {"ok": False, "error": str(exc), "failClosed": True}
    lists = {name.lower(): count for name, count in (info.get("lists") or {}).items()}
    unexpected = set(lists) - ALLOWED_LISTS
    missing = ALLOWED_LISTS - set(lists)
    pep_loaded = any("pep" in name or "opensanctions" in name for name in lists)
    ok = not unexpected and not missing and not pep_loaded
    return {
        "ok": ok,
        "version": info.get("version"),
        "lists": lists,
        "hashes": info.get("listHashes") or {},
        "unexpected": sorted(unexpected),
        "missing": sorted(missing),
        "pepLoaded": pep_loaded,
        "failClosed": not ok,
        "bind": url,
    }


def screen_name(name: str, entity_type: str = "person", base: str | None = None) -> dict[str, Any]:
    status = watchman_status(base)
    queried_at = utc_now()
    if not status["ok"]:
        return {
            "ok": False,
            "failClosed": True,
            "queriedAt": queried_at,
            "query": {"name": name, "type": entity_type},
            "error": status.get("error") or "Watchman lists not ready",
            "hitsAtMinMatch": 0,
            "topScore": None,
        }
    url = status["bind"]
    params = {
        "type": entity_type,
        "name": name,
        "minMatch": "0",
        "limit": "1",
    }
    nearest_payload = get_json(url + "/v2/search?" + urllib.parse.urlencode(params))
    hit_params = dict(params)
    hit_params["minMatch"] = f"{MIN_MATCH:.2f}"
    hit_params["limit"] = "10"
    hit_payload = get_json(url + "/v2/search?" + urllib.parse.urlencode(hit_params))
    nearest = (nearest_payload.get("entities") or [None])[0]
    hits = hit_payload.get("entities") or []
    score = float(nearest["match"]) if nearest and nearest.get("match") is not None else 0.0
    return {
        "ok": True,
        "failClosed": False,
        "queriedAt": queried_at,
        "query": {"name": name, "type": entity_type},
        "topScore": round(score, 6),
        "nearestName": nearest.get("name") if nearest else None,
        "nearestList": nearest.get("sourceList") if nearest else None,
        "nearestSourceID": nearest.get("sourceID") if nearest else None,
        "hitsAtMinMatch": len(hits),
        "minMatch": MIN_MATCH,
        "lists": status["lists"],
        "listHashes": status["hashes"],
        "engineVersion": status["version"],
        "humanDisposition": "pending",
        "freeze": "none",
    }


def pep_screen(name: str) -> dict[str, Any]:
    key = os.environ.get("OPENSANCTIONS_API_KEY", "").strip()
    record = {
        "queriedAt": utc_now(),
        "query": {"name": name, "schema": "Person", "topics": ["role.pep"]},
        "creditsUsed": 0,
        "humanDisposition": "pending",
    }
    if not key:
        record.update(
            {
                "ok": False,
                "status": "blocked",
                "reason": "OPENSANCTIONS_API_KEY is not in the environment. PEP stays off.",
            }
        )
        return record
    body = json.dumps(
        {
            "queries": {
                "q1": {
                    "schema": "Person",
                    "properties": {"name": [name]},
                }
            }
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        OPENSANCTIONS_MATCH + "?topics=role.pep",
        data=body,
        method="POST",
        headers={
            "Authorization": f"ApiKey {key}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        record.update({"ok": False, "status": "error", "reason": str(exc), "failClosed": True})
        return record
    results = (((payload.get("responses") or {}).get("q1") or {}).get("results")) or []
    top = results[0] if results else None
    record.update(
        {
            "ok": True,
            "status": "screened",
            "creditsUsed": 1,
            "topScore": top.get("score") if top else 0,
            "topCaption": (top.get("caption") if top else None),
            "candidates": len(results),
        }
    )
    return record


def idv_partner_status() -> dict[str, Any]:
    return {
        "didit": {
            "mode": "partner",
            "status": "not_connected",
            "reason": "No Didit credential in this environment. RPG does not build a competing IDV engine.",
        },
        "seon": {
            "mode": "partner",
            "status": "not_connected",
            "reason": "No SEON credential in this environment. Device and fraud signals stay with the partner.",
        },
        "builtInIdv": False,
    }
