import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "demo"))
from engine import AuditLog, CaseQueue, evaluate
from scoring import score_case
from screening import screen
from marble_client import decide
from triage import run

CASES = json.load(open(os.path.join(os.path.dirname(__file__), "..", "demo", "cases.json")))

def test_scores_82_82_65_5():
    assert [evaluate(c)["score"] for c in CASES] == [82, 82, 65, 5]
    assert score_case(CASES[0])["score"] == 82

def test_reason_codes_and_no_auto():
    for c in CASES:
        ev = evaluate(c)
        assert ev["reason_codes"] and ev["human_decides"] is True and ev["auto_action"] is None
        assert "fixture" in ev["label"]

def test_fixture_labels():
    assert "FIXTURE" in screen("SYNTH-001", base_url="")["label"]
    assert decide({})["human_decides"] is True

def test_queue_human_only_and_audit_chain():
    audit = AuditLog(); q = CaseQueue(audit)
    q.enqueue(CASES[0], evaluate(CASES[0]), "FIXTURE")
    assert json.loads(q.to_json())[0]["status"] == "pending_human_decision"
    for bad in ("auto_close", "auto_file", "auto_freeze"):
        try:
            q.human_decide(CASES[0]["id"], bad, "officer", "x"); assert False, bad
        except ValueError:
            pass
    try:
        q.human_decide(CASES[0]["id"], "escalate_EDD", "engine", "x"); assert False
    except ValueError:
        pass
    q.human_decide(CASES[0]["id"], "escalate_EDD", "officer-1", "structuring pattern")
    assert audit.verify() is True
    audit.entries[0]["payload"]["score"] = 0  # tamper
    assert audit.verify() is False

def test_triage_4_cases():
    out = run()
    assert len(out) == 4
    assert all(r["status"] == "pending_human_decision" for r in out)
    assert out[0]["audit"].verify() is True

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print("PASS", name)
