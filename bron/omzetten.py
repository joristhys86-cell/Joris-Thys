#!/usr/bin/env python3
"""Zet de beelden van oude cases om naar de nieuwe vorm (beeld + stijl + breedte).
Draait automatisch op GitHub; doet niets als alles al omgezet is."""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = os.path.join(ROOT, "content", "cases")
for f in sorted(os.listdir(d)):
    if not f.endswith(".json"):
        continue
    p = os.path.join(d, f)
    c = json.load(open(p, encoding="utf-8"))
    b = c.get("beelden") or []
    if any(isinstance(x, str) for x in b):
        c["beelden"] = [x if not isinstance(x, str) else
                        {"beeld": x, "stijl": "tegel", "breedte": "vol" if n == 0 else "half"}
                        for n, x in enumerate(b)]
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(c, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        print("omgezet:", f)

# Meer werk: "groot" (ja/nee) wordt "vorm"
p = os.path.join(ROOT, "content", "meer-werk.json")
if os.path.exists(p):
    m = json.load(open(p, encoding="utf-8"))
    veranderd = False
    for b in m.get("beelden", []):
        if "vorm" not in b:
            b["vorm"] = "groot" if b.get("groot") else "vierkant"
            veranderd = True
        if "groot" in b:
            b.pop("groot"); veranderd = True
    if veranderd:
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(m, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        print("omgezet: meer-werk.json")
