"""Own thin rules engine v0. Deterministic, rules-as-data, human decides.

No auto-close, auto-file, or auto-freeze path exists in this module.
Recommendations are advisory; only an explicit human decision is recorded.
"""
import hashlib
import json
import os
from datetime import datetime, timezone

RULES_PATH = os.path.join(os.path.dirname(__file__), "rules.json")
FORBIDDEN_ACTIONS = {"auto_close", "auto_file", "auto_freeze", "close", "file", "freeze"}
HUMAN_DECISIONS = {"escalate_EDD", "review", "close_with_reason", "approve_ros_draft", "return_for_info"}


def load_rules(path=None):
    with open(path or RULES_PATH) as f:
        return json.load(f)


def _fires(when, c):
    if when == "always":
        return True
    if when == "all_amounts_9000_to_9999":
        return bool(c.get("amounts")) and all(9000 <= a < 10000 for a in c["amounts"])
    if when == "amounts_count_gte_3":
        return len(c.get("amounts", [])) >= 3
    if when == "play_ratio_lt_0_02":
        return c.get("play", 0) / max(c.get("cash_in", 1), 1) < 0.02
    if when == "cash_out_gt_90pct_cash_in":
        return c.get("cash_out", 0) > 0.9 * c.get("cash_in", 0)
    if when == "deposits_gte_10":
        return c.get("deposits", 0) >= 10
    if when == "wire_out_gte_40000":
        return c.get("wire_out", 0) >= 40000
    raise ValueError(f"unknown rule condition: {when}")


def evaluate(case, rules_doc=None):
    doc = rules_doc or load_rules()
    hits = []
    for rule in doc["rules"]:
        if rule["type"] == case.get("type") and _fires(rule["when"], case):
            hits.append({
                "code": rule["code"],
                "name": rule["name_en"],
                "name_es": rule["name_es"],
                "points": rule["points"],
            })
    score = max(0, min(100, sum(h["points"] for h in hits)))
    t = doc["thresholds"]
    recommendation = (
        "escalate_EDD" if score >= t["escalate_EDD"]
        else "review" if score >= t["review"]
        else "close_with_reason_candidate"
    )
    return {
        "score": score,
        "reason_codes": [h["code"] for h in hits],
        "indicators": hits,
        "rules_version": doc["version"],
        "label": "fixture score, not measured accuracy",
        "recommendation": recommendation,
        "human_decides": True,
        "auto_action": None,
    }


class AuditLog:
    """Append-only hash chain: hash = sha256(prev_hash + canonical_json(entry))."""

    GENESIS = "0" * 64

    def __init__(self):
        self.entries = []

    def append(self, event, actor, payload):
        entry = {
            "seq": len(self.entries) + 1,
            "ts": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "actor": actor,
            "payload": payload,
            "prev_hash": self.entries[-1]["hash"] if self.entries else self.GENESIS,
        }
        canonical = json.dumps(entry, sort_keys=True, separators=(",", ":"))
        entry["hash"] = hashlib.sha256(canonical.encode()).hexdigest()
        self.entries.append(entry)
        return entry

    def verify(self):
        prev = self.GENESIS
        for e in self.entries:
            if e["prev_hash"] != prev:
                return False
            body = {k: v for k, v in e.items() if k != "hash"}
            canonical = json.dumps(body, sort_keys=True, separators=(",", ":"))
            if hashlib.sha256(canonical.encode()).hexdigest() != e["hash"]:
                return False
            prev = e["hash"]
        return True

    def to_json(self):
        return json.dumps(self.entries, indent=2)


class CaseQueue:
    """JSON-serializable case queue. Engine recommends; human decides."""

    def __init__(self, audit=None):
        self.audit = audit or AuditLog()
        self.cases = {}

    def enqueue(self, case, evaluation, screening_label):
        row = {
            "id": case["id"],
            "type": case["type"],
            "subject": case.get("subject"),
            "status": "pending_human_decision",
            "score": evaluation["score"],
            "reason_codes": evaluation["reason_codes"],
            "recommendation": evaluation["recommendation"],
            "rules_version": evaluation["rules_version"],
            "screening": screening_label,
            "human_decision": None,
        }
        self.cases[case["id"]] = row
        self.audit.append("case_enqueued", "engine", {"id": case["id"], "score": row["score"],
                                                       "reason_codes": row["reason_codes"]})
        return row

    def human_decide(self, case_id, decision, actor, reason):
        if decision in FORBIDDEN_ACTIONS or decision not in HUMAN_DECISIONS:
            raise ValueError(f"decision not allowed (human-only set): {decision}")
        if not actor or actor == "engine":
            raise ValueError("a named human actor is required")
        row = self.cases[case_id]
        row["status"] = "human_decided"
        row["human_decision"] = {"decision": decision, "actor": actor, "reason": reason}
        self.audit.append("human_decision", actor, {"id": case_id, "decision": decision, "reason": reason})
        return row

    def to_json(self):
        return json.dumps(list(self.cases.values()), indent=2)
