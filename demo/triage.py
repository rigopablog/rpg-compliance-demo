"""Own-engine triage v0: rules -> case queue -> hash-chained audit. Human decides.
Marble is fallback only (client-hosted, ELv2); fixture-labeled when not configured."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from engine import AuditLog, CaseQueue, evaluate
from marble_client import decide
from screening import screen
def run(path=None):
    path = path or os.path.join(os.path.dirname(__file__), "cases.json")
    cases = json.load(open(path))
    audit = AuditLog(); queue = CaseQueue(audit); out = []
    for c in cases:
        ev = evaluate(c); scr = screen(c["subject"]); mar = decide(c)
        row = dict(queue.enqueue(c, ev, scr["label"]), score_detail=ev,
                   marble_fallback=mar.get("label", mar.get("source")),
                   human="analyst recommends, officer decides", audit=audit)
        out.append(row)
        print(row["id"], row["type"], f"score={ev['score']}", ev["recommendation"],
              "reasons:", ",".join(ev["reason_codes"]), "screen:", scr["label"],
              "marble-fallback:", row["marble_fallback"], "status:", row["status"])
    print(f"queue={len(out)} cases pending human decision; audit entries={len(audit.entries)} "
          f"hash-chain valid={audit.verify()}; no auto-close/file/freeze")
    return out
if __name__ == "__main__":
    run()
