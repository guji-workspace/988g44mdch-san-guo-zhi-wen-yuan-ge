#!/usr/bin/env python3
"""页首/页末框被截检测：列首格之上、列末格之下仍有字墨（排除通栏横线行）。
用法: edge_scan.py <册…>  读 /tmp/pm<册>/<册>/row_segment 与 data_full/<册>/<页>.png；输出 /home/user/edge_out/<册>.tsv
页判据：≥3 列的该侧条带（框外 8–160px）去横线行后墨占比 ≥0.10 且连续有墨行 ≥40。"""
import sys, os, json, glob, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jz_boundary_scan as S
os.makedirs('/home/user/edge_out', exist_ok=True)
for v in sys.argv[1:]:
    rows = []
    for f in sorted(glob.glob(f'/tmp/pm{v}/{v}/row_segment/p*.json')):
        p = int(os.path.basename(f)[1:5])
        try:
            d = json.load(open(f))['cells']; im = np.array(Image.open(f'data_full/{v}/{p}.png').convert('L')) < 128
        except Exception: continue
        h, W = im.shape
        hit = {'top': [], 'bottom': []}
        for col in d['columns']:
            cs = [c for c in col['cells'] if c['kind'] != 'b']
            if len(cs) < 6: continue
            bx = [S.cell_box(c, W) for c in cs]
            x0 = int(min(b[0] for b in bx)); x1 = int(max(b[2] for b in bx))
            if x1 - x0 < 40: continue
            ymin = int(min(b[1] for b in bx)); ymax = int(max(b[3] for b in bx))
            for side, a, e in (('top', max(0, ymin - 160), ymin - 8), ('bottom', ymax + 8, min(h - 3, ymax + 160))):
                if e - a < 30: continue
                strip = im[a:e, x0:x1]
                rowf = strip.mean(axis=1)
                keep = rowf < 0.5
                if keep.sum() < 30: continue
                inked = (rowf > 0.03) & keep
                # 最长连续有墨行
                best = cur = 0
                for t in inked:
                    cur = cur + 1 if t else 0; best = max(best, cur)
                dens = float(strip[keep].mean())
                if dens >= 0.06 and best >= 30: hit[side].append((col['col'], round(dens, 2), best))
        for side in ('top', 'bottom'):
            if len(hit[side]) >= 3: rows.append((v, p, side, len(hit[side])))
    open(f'/home/user/edge_out/{v}.tsv', 'w').write('\n'.join('\t'.join(map(str, r)) for r in rows) + '\n')
    print(v, len(rows), flush=True)
