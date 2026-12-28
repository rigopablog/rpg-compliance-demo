"""Marble decision client stub. Env names only: MARBLE_BASE_URL, MARBLE_API_KEY, MARBLE_SCENARIO_ID.
POST /v1/decisions per docs.checkmarble.com. No key = fixture, never auto-decide."""
import os, json, urllib.request
def decide(trigger_object):
    base=os.environ.get("MARBLE_BASE_URL",""); key=os.environ.get("MARBLE_API_KEY",""); sid=os.environ.get("MARBLE_SCENARIO_ID","")
    if not (base and key and sid):
        return {"source":"fixture","label":"FIXTURE - Marble not configured","outcome":"review","human_decides":True}
    body=json.dumps({"scenario_id":sid,"trigger_object":trigger_object}).encode()
    req=urllib.request.Request(f"{base.rstrip('/')}/v1/decisions",data=body,headers={"Content-Type":"application/json","Authorization":f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req,timeout=5) as r: data=json.loads(r.read())
        data["source"]="marble"; data["human_decides"]=True; return data
    except Exception as e:
        return {"source":"fixture","label":f"FIXTURE - Marble unreachable: {type(e).__name__}","outcome":"review","human_decides":True}
