#!/usr/bin/env python3
"""页首/页末叠框条带：edge_strip.py <输出前缀> <册:页:top|bottom>…  取 /home/user/work/rp/<册>/cell_shrink 叠框(W−x)，裁450px带，缩50%，6 张一拼。"""
import sys, json
from PIL import Image, ImageDraw
pre = sys.argv[1]; tiles = []
for spec in sys.argv[2:]:
    v, p, side = spec.split(':'); p = int(p)
    d = json.load(open(f'/home/user/work/rp/{v}/cell_shrink/p{p:04d}.json'))['char_index']
    im = Image.open(f'data_full/{v}/{p}.png').convert('RGB'); W, H = im.size; dr = ImageDraw.Draw(im)
    for col in d['columns']:
        for c in col['chars']:
            b = c['bbox_page']; dr.rectangle([W - b[2], b[1], W - b[0], b[3]], outline=(255, 0, 0) if c.get('sub') else (0, 160, 0), width=3)
    t = im.crop((0, 0, W, 450)) if side == 'top' else im.crop((0, H - 450, W, H))
    t = t.resize((W // 2, 225)); tl = Image.new('RGB', (W // 2, 245), 'white'); tl.paste(t, (0, 20)); ImageDraw.Draw(tl).text((3, 4), spec, fill=(0, 0, 0)); tiles.append(tl)
for i in range(0, len(tiles), 6):
    g = tiles[i:i + 6]; w = max(t.size[0] for t in g)
    m = Image.new('RGB', (w * 2 + 10, 255 * 3), 'white')
    for k, t in enumerate(g): m.paste(t, ((k % 2) * (w + 10), (k // 2) * 255))
    m.save(f'{pre}{i // 6}.png'); print(f'{pre}{i // 6}.png', m.size)
