"""detect 的版框偏小（高<正常的 85%）时，用本册正常页的中位框替换；中位框内墨密度太低则当空白（块记 None）。
用法: fix_diag.py <djvu> <diag.json> <out.json>"""
import sys, json, numpy as np
from detect import dec, SUB
djvu, src, out = sys.argv[1:4]
D = json.load(open(src))
def ok(b, ref=None): return b is not None
hs = {0: [], 1: []}
for r in D:
    for k in (0, 1):
        b = r['blocks'][k]
        if b: hs[k].append(b[3]-b[2])
med = {}
for k in (0, 1):
    h = np.median(hs[k]); good = [r['blocks'][k] for r in D if r['blocks'][k] and abs((r['blocks'][k][3]-r['blocks'][k][2])-h) < 0.05*h]
    med[k] = [int(np.median([g[i] for g in good])) for i in range(4)]
print('median blocks', med)
fixed = []; blanked = []
for r in D:
    for k in (0, 1):
        b = r['blocks'][k]; m = med[k]; h = m[3]-m[2]
        if b is None or (b[3]-b[2]) < 0.9*h or (b[1]-b[0]) < 0.9*(m[1]-m[0]):
            d = dec(djvu, r['page'])
            x0,x1,t,bt = [v//SUB for v in m]
            seg = d[t:bt, x0:x1]
            dens = float(seg.mean()) if seg.size else 0
            if dens < 0.03:
                r['blocks'][k] = None; blanked.append((r['page'], k, round(dens,3)))
            else:
                r['blocks'][k] = list(m); fixed.append((r['page'], k, round(dens,3)))
json.dump(D, open(out, 'w'))
print('fixed', len(fixed), 'blanked', len(blanked)); print('blank dens sample', blanked[:10]); print('fixed dens min', min([f[2] for f in fixed] or [0]))
