"""Watchman screening client. Private network only; fixture fallback labeled."""
import os, json, urllib.request, urllib.parse
def screen(name, base_url=None, timeout=3):
    base = base_url or os.environ.get("WATCHMAN_BASE_URL","")
    if not base:
        return {"source":"fixture","label":"FIXTURE - Watchman not configured","name":name,"hits":[],"disposition":"human_review_required"}
    q=urllib.parse.urlencode({"name":name,"type":"person","limit":5,"minMatch":0.80})
    try:
        with urllib.request.urlopen(f"{base.rstrip('/')}/v2/search?{q}",timeout=timeout) as r:
            data=json.loads(r.read())
        return {"source":"watchman","label":"Watchman live","name":name,"raw":data,"disposition":"human_review_required"}
    except Exception as e:
        return {"source":"fixture","label":f"FIXTURE - Watchman unreachable: {type(e).__name__}","name":name,"hits":[],"disposition":"human_review_required"}
