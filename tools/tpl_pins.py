#!/usr/bin/env python3
"""tpl_dp.py 的结果 → seg pin 命令（--ys 整列按格线重排）。
用法: tpl_pins.py <册> <页> <tpl 输出目录> [--write]   （要 env.sh；pin 草稿到 /tmp/sp/<册>-<页>-<列>）
列坐标 = 页坐标 y − 本列偏移（取 main 包 cell_shrink 该列 bbox_page.y0−bbox_col.y0 的中位数）。
格线取相邻字窗之间的中点；首尾外延 6px。"""
import json, sys, statistics as st, subprocess, os
v, p, d = sys.argv[1], int(sys.argv[2]), sys.argv[3]
write = '--write' in sys.argv
res = json.load(open(f'{d}/{v}-{p}.json'))
cs = {c['col']: c for c in json.load(open(f'/home/user/work/prod_new/{v}/cell_shrink/p{p:04d}.json'))['char_index']['columns']}
for col, r in sorted(res.items(), key=lambda kv: int(kv[0])):
    col = int(col)
    def _off(c):
        a = [x['bbox_page'][1] - x['bbox_col'][1] for x in cs.get(c, {}).get('chars', []) if x.get('cell_type') == 'char']
        return st.median(a) if a else None
    off = _off(col)
    if off is None:                       # 本列主包无格：取邻列偏移的平均
        o2 = [o for o in (_off(col - 1), _off(col + 1)) if o is not None]
        off = sum(o2) / len(o2)
    b = r['boxes']
    ys = [b[0][2] - 6]
    for i in range(len(b) - 1):
        ys.append((b[i][4] + b[i + 1][2]) / 2)
    ys.append(b[-1][4] + 6)
    # 首格不超过 1.4em 高、末格同（防斑点把首尾格撑高，13:99:2 曾因此 TALL）
    em = st.median([x['bbox_page'][3] - x['bbox_page'][1] for c_ in (6, 7, 8) for x in cs.get(c_, {}).get('chars', []) if x.get('cell_type') == 'char'] or [130])
    if len(ys) > 2:
        ys[0] = max(ys[0], ys[1] - 1.4 * em)
        ys[-1] = min(ys[-1], ys[-2] + 1.4 * em)
    ys = [max(0, round(y - off)) for y in ys]
    tgt = f'{int(v):02d}:{p}:{col}'
    cmd = ['guji', 'seg', 'pin', tgt, '--ys', ','.join(map(str, ys)), '--out', f'/tmp/sp/{v}-{p}-{col}', '-w', '.']
    if write:
        cmd += ['--write', '--why', f'卷首页题列字形模板DP对位（三国志线12-20，tools/tpl_dp.py；参校本字串{len(b)}字）']
    out = subprocess.run(cmd, capture_output=True, text=True)
    print(tgt, 'off', off, (out.stdout + out.stderr).strip().splitlines()[-3:] if out.returncode else 'ok', flush=True)
