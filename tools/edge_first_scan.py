#!/usr/bin/env python3
"""T5 右缘半列页清单：读主包 border_detect 的竖线 + 原图余白条，套 crop_fix.fix_edge_half_first 同口径判据（只判页，不改产物）。
用法: edge_first_scan.py <册> [包根=/tmp/pm<册>/<册>]  输出 页\t首线\t首/列距\t末列/列距\t余白墨占比；原图 data_full/<册>/<页>.png（W−x 坐标）"""
import json, os, sys, glob
import numpy as np
from PIL import Image
v = sys.argv[1]; root = sys.argv[2] if len(sys.argv) > 2 else f'/tmp/pm{v}/{v}'
LO, HI, LLO, LHI, INK = 0.55, 1.0, 0.7, 1.35, 0.03
rows = []
for f in sorted(glob.glob(f'{root}/border_detect/p*.json')):
    p = int(os.path.basename(f)[1:5]); d = json.load(open(f)); b = d['borders']
    ec = b.get('expected_cols') or 8; vs = b['verticals']
    if len(vs) != ec + 1 or ec < 4: continue
    top = b['top']['y_at_right'] if b.get('top') else 0.0; bot = b['bottom']['y_at_right'] if b.get('bottom') else d['line_index']['height'] - 1
    ym = (top + bot) / 2.0
    xs = [x['x_at_top'] + x.get('slope', 0.0) * ym for x in vs]
    if xs != sorted(xs): continue
    w = [xs[i + 1] - xs[i] for i in range(ec)]; rest = w[:-1]; med = float(np.median(rest))
    if med <= 0 or max(rest) > 1.25 * med or min(rest) < 0.75 * med: continue
    gap, last = xs[0], w[-1]
    if not (LO * med <= gap <= HI * med and LLO * med <= last <= LHI * med): continue
    W = d['line_index']['width']
    im = np.asarray(Image.open(f'data_full/{v}/{p}.png').convert('L'))
    c1, c0 = (W - 1) - 6, int(round((W - 1) - gap)) + 6
    r0, r1 = int(top + 0.1 * (bot - top)), int(bot - 0.1 * (bot - top))
    if c1 - c0 < 0.3 * med: continue
    st = im[r0:r1, max(c0, 0):c1] < 128
    bad = st.mean(axis=0) >= 0.45
    if bad.any(): bad = np.convolve(bad.astype(np.uint8), np.ones(9, np.uint8), mode='same') > 0
    st = st[:, ~bad]
    ink = float(st.mean()) if st.size else 0.0
    if ink >= INK: rows.append((p, round(gap), round(gap / med, 2), round(last / med, 2), round(ink, 3)))
print(f'册{v}: {len(rows)} 页', file=sys.stderr)
for r in rows: print(v, *r, sep='\t')
