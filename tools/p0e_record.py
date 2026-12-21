#!/usr/bin/env python3
"""P0-E：逐册写切分检查证据（seg-hardgate/<册>.json，detectors 口径）。数字全部取自扫描产物，不自己估：
  cq 格数＝cq_scan 日志；cq 命中＝seg-hardgate/cq/<册>.tsv 里 max≥0.5 的行数；
  tail_overrun 命中＝seg audit 的 summary.json（n_p0）；main 包标签＝`guji products pack list` 的 ★ 行（main_labels.txt）。
用法：python3 tools/p0e_record.py <cq_scan 日志…> —— 需先 eval gsecrets、设 GUJI_MANAGER_VERSION／PYTHONPATH（manager dev＋cv dev）。不要 bash -x。"""
import csv, json, re, subprocess, sys, os
WS = os.environ.get("GUJI_WORKSPACE") or os.getcwd()
labels = dict(l.strip().split("|")[:2] for l in open("/home/user/work/main_labels.txt"))
cq = {}
for f in sys.argv[1:]:
    for l in open(f, encoding="utf-8"):
        m = re.match(r"(\d\d)：(\d+) 格", l)
        if m:
            cq[m.group(1)] = int(m.group(2))          # 后给的日志覆盖前面的（重扫）
G = os.path.join(os.path.dirname(subprocess.check_output("ls -d /root/.guji/runtimes/manager-0.8.29-*/bin/python | head -1", shell=True, text=True).strip()), "guji")
for v in sorted(cq):
    rows = list(csv.DictReader(open(f"{WS}/seg-hardgate/cq/{v}.tsv", encoding="utf-8"), delimiter="\t"))
    hits = sum(1 for r in rows if float(r["max"]) >= 0.5)
    s = json.load(open(f"/home/user/work/audit/{v}/summary.json"))
    cov = s["coverage"][v]["tail_overrun"]
    n0, n1 = s["n_p0"], s["n_p1"]
    note = (f"检测函数口径（用户 12-21 批『只写有数据来源的项』）：①cut-gate cellq_v1 全册扫 {cq[v]} 格（--min 0.3，写 {len(rows)} 行，≥0.5 的 {hits} 格），"
            f"这些格出页时按 cq/{v}.tsv 排除；②seg audit tail_overrun 扫了 {cov['pages']}/{cov['of']} 页（其余为无列的非正文页），P0 命中 {n0} 列、P1 {n1} 列，"
            f"**尚未逐列看图处置**（open_hits 如实写 {n0}，P1 后 end_ink_absorb 开了才可能消）。未跑：T3 夹注交界、wide_col、seam、all_cut、premain 其余扫描，不写。"
            f" cq 与 audit 用的是本机取的 main 包 {labels[v]}。")
    cmd = [G, "pipeline", "seg", "hardgate", v, "--record-detectors", "--pack", labels[v], "--cq-scanned", str(cq[v]), "--cq-hits", str(hits),
           "--detector", f"tail_overrun=all/{n0}/0", "--open-hits", str(n0), "--look-note", note, "--by", "WYG-三国志线", "-w", WS]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(v, "cq", cq[v], hits, "tail P0", n0, "→", (r.stdout.strip().splitlines() or [""])[-1][:100], r.stderr.strip()[-200:])
