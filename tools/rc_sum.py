#!/usr/bin/env python3
"""读回一条 roundcheck 单：关键指标 + premain 命中里不在常设放行单的列。用法: guji job show N --json | rc_sum.py <册>"""
import sys, json
d = json.load(sys.stdin); v = sys.argv[1]
allow = set()
try:
    for l in open(f"seg-hardgate/allow/{v}_allow.tsv", encoding="utf-8"):
        p = l.split("\t")
        if len(p) >= 3 and not l.startswith("#"): allow.add((p[1], p[2]))
except OSError: pass
for r in d["results"]:
    if r["name"] == "roundcheck":
        s = r["data"]["summary"]
        print("gate", {k: s["gate"].get(k) for k in ("blocked", "n_regress", "n_bad_pages")}, "human_lost", s.get("human_lost"),
              "admit_changed", s.get("admit_changed"), "4a", s.get("exit_4a", {}).get("pass"), "待审", s["pending"]["total"], s["diff"]["flips"])
    if r["name"] == "seg_premain":
        rows = [l.split("\t") for l in r["data"].get("text", "").splitlines()[1:]]
        cols = sorted({(a[1], a[2]) for a in rows if len(a) > 2})
        miss = [c for c in cols if c not in allow]
        print("premain 列", len(cols), "未登记", miss)
