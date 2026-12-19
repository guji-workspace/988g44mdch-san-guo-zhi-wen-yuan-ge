#!/usr/bin/env python3
"""后汉书线（抄汉书02线）：把 cellq 高分格叠框裁图（x=W−x；红=目标格，蓝=本列别的正文，绿=夹注），多格拼一张。
用法：cellq_crops.py <列表tsv(册\\t页:列:格\\t…)> <输出前缀> [每张格数=8]  （读 products/<册>/row_segment、data_full/<册>/<页>.png）"""
import json, sys, re
from PIL import Image, ImageDraw
rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[1]) if l.strip()]
pre = sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 8
base = '/home/user/988g44mdch-san-guo-zhi-wen-yuan-ge'
tiles = []
cache = {}
for r in rows:
    v, cid = r[0], r[1]
    m = re.match(r'(\d+):(\d+):(\d+)([ab]?)', cid); p, ci, sl, sub = int(m[1]), int(m[2]), int(m[3]), m[4]
    k = (v, p)
    if k not in cache:
        im = Image.open(f'{base}/data_full/{v}/{p}.png').convert('RGB')
        d = json.load(open(f'{base}/products/{v}/row_segment/p{p:04d}.json'))['cells']
        cache[k] = (im, d)
    im, d = cache[k]; W, H = im.size
    col = next((c for c in d['columns'] if c.get('col') == ci), d['columns'][ci - 1])
    dr = ImageDraw.Draw(im := im.copy())
    tgt = None; xs = []; ys = []
    for c in col['cells']:
        pts = [(W - x, y) for x, y in c['quad_page']]
        xs += [a for a, b in pts]; ys += [b for a, b in pts]
        is_t = c['slot'] == sl and (c.get('sub') or '') == sub
        dr.polygon(pts, outline=(230, 0, 0) if is_t else ((0, 150, 70) if c.get('sub') else (30, 90, 220)), width=4 if is_t else 2)
        if is_t: tgt = pts
    if tgt is None:
        print('找不到格', v, cid); continue
    ty0 = min(b for a, b in tgt); ty1 = max(b for a, b in tgt); h = ty1 - ty0
    x0, x1 = max(0, min(xs) - 30), min(W, max(xs) + 30)
    y0, y1 = max(0, ty0 - 2.5 * h - 40), min(H, ty1 + 2.5 * h + 40)
    t = im.crop((int(x0), int(y0), int(x1), int(y1)))
    sc = 520 / t.size[1]; t = t.resize((max(1, int(t.size[0] * sc)), 520))
    tile = Image.new('RGB', (max(t.size[0], 150), 548), 'white'); tile.paste(t, (0, 28))
    ImageDraw.Draw(tile).text((3, 8), f'{v}:{cid}', fill=(0, 0, 0))
    tiles.append(tile)
for i in range(0, len(tiles), per):
    g = tiles[i:i + per]; w = sum(t.size[0] + 6 for t in g)
    out = Image.new('RGB', (w, 548), 'white'); x = 0
    for t in g: out.paste(t, (x, 0)); x += t.size[0] + 6
    f = f'{pre}{i // per:02d}.jpg'; out.save(f, quality=80); print(f, out.size)
