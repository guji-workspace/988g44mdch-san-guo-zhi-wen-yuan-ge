#!/usr/bin/env python3
"""P-MISS 合框拆分提案：pm_prop.py <seg_suspect子集.tsv> <pm_ov根> <输出tsv>
只处理 type=merge，且 row_segment 目标槽高 ≥1.45×本列中位高（槽号与 cell_shrink 一致的判据）的格。
在槽内取 35–65% 区间里平滑墨量最低行为提案 y（overlay 墨=三通道<110，排除红框线）。输出 vol 页 列 槽 y0 y1 提案y 高/中位。"""
import csv, json, sys, numpy as np
from PIL import Image
tsv, root, out = sys.argv[1:4]
o = open(out, 'w'); o.write('vol\tpage\tcol\tslot\ty0\ty1\tprop_y\tratio\tcq\n')
n = 0
for r in csv.DictReader(open(tsv), delimiter='\t'):
    if r['type'] != 'merge': continue
    v = r['vol']; p, c, s = r['cell'].split(':')
    d = f'{root}/{v}-{p}-{c}'
    try: it = json.load(open(d + '/item.json')); im = np.array(Image.open(d + '/overlay.png').convert('RGB')).astype(int)
    except Exception: continue
    cells = it['expected']['cells']
    if not s.isdigit(): continue
    sl = int(s); t = next((x for x in cells if x['slot'] == sl and not x['sub']), None)
    if not t: continue
    hs = [x['y1'] - x['y0'] for x in cells if x['kind'] == 'char' and not x['sub']]
    med = float(np.median(hs)); h = t['y1'] - t['y0']
    if h < 1.45 * med: continue
    dark = im.max(axis=2) < 110
    y0, y1 = int(t['y0']), int(t['y1'])
    prof = dark[y0:y1, 22:-22].sum(axis=1).astype(float)
    k = np.convolve(prof, np.ones(7) / 7, mode='same')
    lo, hi = int(len(k) * 0.35), int(len(k) * 0.65)
    j = lo + int(np.argmin(k[lo:hi]))
    o.write(f"{v}\t{p}\t{c}\t{sl}\t{y0}\t{y1}\t{y0 + j}\t{h / med:.2f}\t{r['cq']}\n"); n += 1
print(n, 'proposals')
