#!/usr/bin/env python3
"""T3：扫 经验/批量单号.tsv 的 rerun-T3 单，成功且还没交轮检的册交 roundcheck（--rc-body）；轮检单追加为 roundcheck-T3。用法: t3_rc.py [--dry]"""
import os, re, subprocess, sys, time
K = os.environ.get("KIND", "T3")
WS = "/home/user/988g44mdch-san-guo-zhi-wen-yuan-ge"
dry = "--dry" in sys.argv
def gj(*a):
    p = subprocess.run(["/home/user/gj.sh", *a], capture_output=True, text=True); return p.stdout + p.stderr
rows = [l.rstrip("\n").split("\t") for l in open(f"{WS}/经验/批量单号.tsv", encoding="utf-8") if l.strip()]
rerun = {}   # 册 -> 最新 rerun 单号
rc = {}      # 册 -> 已交轮检的 rerun 单号
for r in rows:
    if len(r) < 3: continue
    if r[1] in (f"rerun-{K}",): rerun[r[0]] = r[2]
    if r[1] == f"roundcheck-{K}" and len(r) >= 5: rc[(r[0], r[4])] = r[2]
only = [a for a in sys.argv[1:] if not a.startswith("--")]
for v, j in sorted(rerun.items()):
    if only and v not in only: continue
    if (v, j) in rc: print(v, j, "已交轮检", rc[(v, j)]); continue
    out = gj("job", "show", j)
    head = next((l for l in out.splitlines() if re.match(r"^\S\s+#\d+ ", l)), "")
    if "succeeded" not in head:
        print(v, j, head[:60]); continue
    m = re.findall(r"结果 pack (\S+)", out)
    if not m: print(v, j, "成功但没读到结果 pack"); continue
    label = m[-1]
    if dry: print(v, j, "待提轮检", label); continue
    o = gj("job", "submit", "--kind", "roundcheck", "--book", v, "--book-id", "988g44mdch", "--cv", "v0.11.29", "--manager-min", "0.8.24",
           "--corpus", "6", "--ws-repo", "guji-workspace/988g44mdch-san-guo-zhi-wen-yuan-ge", "--rc-pack", label, *([] if K.startswith("T1") else ["--rc-body"]), "--priority", "3",
           "--why", f"后汉书 {K} {v} 轮检")
    mm = re.search(r"已排队 #(\d+)", o)
    print(v, j, label, "→", mm.group(0) if mm else o[-200:])
    if mm:
        open(f"{WS}/经验/批量单号.tsv", "a", encoding="utf-8").write(f"{v}\troundcheck-{K}\t{mm.group(1)}\t{time.strftime('%FT%TZ', time.gmtime())}\t{j}\t{label}\n")
