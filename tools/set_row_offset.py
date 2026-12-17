#!/usr/bin/env python3
"""给 page_pins.jsonl 的指定页钉行写 row_offset（cv>=0.11.29）。用法: set_row_offset.py <page_pins.jsonl> 册:页:k ...  （k 取 +1/-1，来自包里 align_ref.coord_note「第 c±1 行」）"""
import json, sys
f = sys.argv[1]
want = {}
for s in sys.argv[2:]:
    v, p, k = s.split(":"); want[(v, int(p))] = int(k)
out, hit = [], set()
for l in open(f, encoding="utf-8"):
    if not l.strip(): continue
    d = json.loads(l)
    key = (d["book"], d["page"])
    if key in want:
        d["row_offset"] = want[key]; hit.add(key)
    out.append(json.dumps(d, ensure_ascii=False) + "\n")
miss = set(want) - hit
if miss: sys.exit(f"没找到钉行: {sorted(miss)}")
open(f, "w", encoding="utf-8").writelines(out)
print("改了", len(hit), "行")
