#!/usr/bin/env python3
"""QA measurer: summarise an adrtrail export folder (stdlib only).

python3 -I logcheck.py EXPORT_DIR
Reads EXPORT_DIR/decision-log.json (a JSON array of decisions, or an object with a 'decisions' array; each decision has
id, status and optionally assumptions [{id, status}] and links [strings]). Prints 'entries N', then per decision
'<id> | <status> | <links joined by space>', then 'assumption <id> <status>' for every assumption, then
'md_bytes N' for decision-log.md (or 'md missing').
"""
import json
import os
import sys


def main(d):
    p = os.path.join(d, "decision-log.json")
    try:
        data = json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError) as e:
        print("no json:", type(e).__name__)
        return
    if isinstance(data, dict):
        data = data.get("decisions", [])
    print("entries", len(data))
    seen = {}
    for x in data:
        if not isinstance(x, dict):
            continue
        links = x.get("links") or []
        links = [l if isinstance(l, str) else json.dumps(l, sort_keys=True) for l in links]
        print("%s | %s | %s" % (x.get("id"), x.get("status"), " ".join(links)))
        for a in x.get("assumptions") or []:
            if isinstance(a, dict):
                seen[a.get("id")] = a.get("status")
    for k in sorted(seen, key=str):
        print("assumption %s %s" % (k, seen[k]))
    md = os.path.join(d, "decision-log.md")
    print("md_bytes %d" % os.path.getsize(md) if os.path.exists(md) else "md missing")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
