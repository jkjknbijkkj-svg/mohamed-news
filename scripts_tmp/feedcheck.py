import json, sys
from datetime import datetime, timezone
sys.path.insert(0, ".")
from newsbot import collect
from newsbot.config import load_sources
cfg = load_sources()
cands = json.load(open("scripts_tmp/candidates.json"))
items, health = collect.fetch_all({**cfg, "sources": cands})
now = datetime.now(timezone.utc)
for h in health:
    mine = [i for i in items if i.domain and any(c["id"] == h["id"] and c["domain"] in i.domain for c in cands)]
    fresh = [i for i in mine if (now - i.published).total_seconds() < 36 * 3600]
    print("FEED", h["id"], "ok" if h["ok"] else "FAIL", "items", h["count"], "fresh36h", len(fresh), h["error"][:120])
