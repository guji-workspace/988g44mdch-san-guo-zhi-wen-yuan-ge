#!/usr/bin/env python3
"""geo_scan 命中格裁图：geo_crops.py <hits.tsv(含 vol page col id)> <包根> <输出前缀> [每张=10]
目标格红框，同列其它格蓝框；画框一律 W−x；裁列条带，纵向含上下各 1 格。"""
import json, sys
from PIL import Image, ImageDraw
rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[1]) if l.strip() and not l.startswith('vol')]
root, pre = sys.argv[2], sys.argv[3]; per = int(sys.argv[4]) if len(sys.argv) > 4 else 10
tiles = []; cache = {}
for r in rows:
    v, p, cid = r[0], int(r[1]), r[3]
    if (v, p) not in cache:
        cache[(v, p)] = (Image.open(f'data_full/{v}/{p}.png').convert('RGB'), json.load(open(f'{root}/{v}/cell_shrink/p{p:04d}.json'))['char_index'])
    im, ci = cache[(v, p)]; W, H = im.size; im = im.copy(); dr = ImageDraw.Draw(im)
    tg = None; col = None
    for c in ci['columns']:
        for x in c['chars']:
            if x['id'] == cid: tg, col = x, c
    if not tg: continue
    xs = []; ys = []
    for x in col['chars']:
        b = x['bbox_page']; dr.rectangle([W - b[2], b[1], W - b[0], b[3]], outline=(255, 0, 0) if x is tg else (0, 0, 255), width=3)
    b = tg['bbox_page']; h = b[3] - b[1]
    x0, x1 = int(W - b[2] - 40), int(W - b[0] + 40); y0, y1 = max(0, int(b[1] - h)), min(H, int(b[3] + h))
    t = im.crop((max(0, x0), y0, min(W, x1), y1)); t = t.resize((int(t.width * 360 / t.height), 360)) if t.height > 360 else t
    d2 = ImageDraw.Draw(t); d2.text((2, 2), f'{v}:{cid[3:]} {r[5]}', fill=(255, 0, 255)); tiles.append(t)
for i in range(0, len(tiles), per):
    g = tiles[i:i + per]; w = sum(t.width + 6 for t in g); sheet = Image.new('RGB', (w, max(t.height for t in g)), 'white'); x = 0
    for t in g: sheet.paste(t, (x, 0)); x += t.width + 6
    sheet.save(f'{pre}{i // per:02d}.jpg', quality=75); print(f'{pre}{i // per:02d}.jpg', sheet.size)
