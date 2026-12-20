#!/usr/bin/env python3
"""P-MISS 量 y 图：pm_sheet.py <seg_suspect子集.tsv> <pm_ov根> <输出目录> [每张格数=6] [类型过滤]
每格裁本列叠框图（guji seg pin 出的 overlay，坐标=列图坐标），目标格上下各带一格，画 20px 水平刻度线并标 y；红框=目标格。"""
import csv, json, sys, os
from PIL import Image, ImageDraw
tsv, root, out = sys.argv[1:4]; per = int(sys.argv[4]) if len(sys.argv) > 4 else 6
flt = sys.argv[5] if len(sys.argv) > 5 else None
os.makedirs(out, exist_ok=True)
rows = [r for r in csv.DictReader(open(tsv), delimiter='\t') if not flt or r['type'] == flt]
tiles = []
for r in rows:
    v = r['vol']; p, c, s = r['cell'].split(':')
    d = f'{root}/{v}-{p}-{c}'
    try:
        it = json.load(open(d + '/item.json')); im = Image.open(d + '/overlay.png').convert('RGB')
    except Exception:
        continue
    cells = it['expected']['cells']
    sl = int(''.join(ch for ch in s if ch.isdigit())); sub = s[len(str(sl)):] or None
    ti = next((i for i, x in enumerate(cells) if x['slot'] == sl and (x['sub'] or None) == sub), None)
    if ti is None: continue
    t = cells[ti]
    lo = cells[ti - 1]['y0'] if ti > 0 else t['y0'] - 80
    hi = cells[ti + 1]['y1'] if ti + 1 < len(cells) else t['y1'] + 80
    y0, y1 = int(max(0, lo - 10)), int(min(im.size[1], hi + 10))
    cr = im.crop((0, y0, im.size[0], y1)); dr = ImageDraw.Draw(cr)
    for y in range((y0 // 20 + 1) * 20, y1, 20):
        dr.line([(0, y - y0), (im.size[0], y - y0)], fill=(0, 120, 255) if y % 100 else (255, 0, 255), width=1)
        dr.text((2, y - y0 - 10), str(y), fill=(0, 0, 255))
    dr.text((2, 2), f"{v}:{r['cell']} {r['type']} {r['cq']}", fill=(200, 0, 0))
    tiles.append((cr, f"{v}:{r['cell']}"))
idx = open(out + '/index.tsv', 'w')
for k in range(0, len(tiles), per):
    grp = tiles[k:k + per]; H = max(t[0].size[1] for t in grp); W = sum(t[0].size[0] + 6 for t in grp)
    sh = Image.new('RGB', (W, H), 'white'); x = 0
    for t, name in grp:
        sh.paste(t, (x, 0)); x += t.size[0] + 6; idx.write(f'm{k // per:02d}\t{name}\n')
    sh.save(f'{out}/m{k // per:02d}.png')
print(len(tiles), 'tiles')
