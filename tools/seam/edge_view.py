#!/usr/bin/env python3
"""看页首/页末：edge_view.py <输出前缀> <册:页:top|bottom>…  取 /tmp/pm<册>（或 /tmp/pm<册>n 若给 ROOT）主包叠框，裁 450px 条带，缩 50%，拼图。"""
import sys, os, json
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jz_boundary_scan as S
pre = sys.argv[1]; tiles = []
for spec in sys.argv[2:]:
    v, p, side = spec.split(':'); p = int(p)
    root = os.environ.get('ROOT', f'/tmp/pm{v}/{v}')
    d = json.load(open(f'{root}/row_segment/p{p:04d}.json'))['cells']
    im = Image.open(f'data_full/{v}/{p}.png').convert('RGB'); W, h = im.size
    dr = ImageDraw.Draw(im)
    for col in d['columns']:
        for c in col['cells']:
            a, b, cc, dd = S.cell_box(c, W)
            dr.rectangle([a, b, cc, dd], outline={'jiazhu_a': 'orange', 'jiazhu_b': 'blue'}.get(c['kind'], 'red'), width=3)
    t = im.crop((0, 0, W, 450)) if side == 'top' else im.crop((0, h - 450, W, h))
    t = t.resize((W // 2, 225)); tl = Image.new('RGB', (W // 2, 245), 'white'); tl.paste(t, (0, 20)); ImageDraw.Draw(tl).text((3, 4), spec, fill=(0, 0, 0)); tiles.append(tl)
for i in range(0, len(tiles), 6):
    g = tiles[i:i + 6]; w = max(t.size[0] for t in g)
    m = Image.new('RGB', (w * 2 + 10, 255 * 3), 'white')
    for k, t in enumerate(g): m.paste(t, ((k % 2) * (w + 10), (k // 2) * 255))
    m.save(f'{pre}{i // 6}.png'); print(f'{pre}{i // 6}.png', m.size)
