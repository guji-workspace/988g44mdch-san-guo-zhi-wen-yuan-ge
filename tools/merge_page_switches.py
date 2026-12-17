#!/usr/bin/env python3
"""把 ai-team 批D 开关表里指定册(sgz 06/11/13/14)的行换进中心库 corpus/page_switches.jsonl；其他册的行原样保留。
用法: merge_page_switches.py <central.jsonl> <table_dir> <册...>   （原地写）"""
import json, sys
central, tdir, books = sys.argv[1], sys.argv[2], sys.argv[3:]
keep = [l for l in open(central, encoding="utf-8") if l.strip() and json.loads(l)["book"] not in books]
new = []
for b in books:
    for l in open(f"{tdir}/page_switches-sgz{b}.jsonl", encoding="utf-8"):
        d = json.loads(l)
        if "jiazhu_seam_snap" in d["set"]:
            continue  # 开关表现状已删；防旧表混入
        new.append(json.dumps(d, ensure_ascii=False) + "\n")
open(central, "w", encoding="utf-8").writelines(keep + new)
print(f"kept {len(keep)} new {len(new)}")
