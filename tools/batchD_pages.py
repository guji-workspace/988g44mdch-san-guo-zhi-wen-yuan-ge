#!/usr/bin/env python3
"""页级重放页集：某册在 page_switches.jsonl 里出现过的页并集（逗号串）。用法: batchD_pages.py <jsonl> <册>"""
import json, sys
pages = set()
for l in open(sys.argv[1], encoding="utf-8"):
    if not l.strip(): continue
    d = json.loads(l)
    if d["book"] != sys.argv[2]: continue
    for p in d["pages"]:
        if isinstance(p, int): pages.add(p)
        else:
            a, b = str(p).split("-"); pages.update(range(int(a), int(b) + 1))
print(",".join(map(str, sorted(pages))))
