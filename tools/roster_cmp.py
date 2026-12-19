#!/usr/bin/env python3
"""T1 旧新叠框对比：roster_cmp.py <册> <旧包根> <新包根> [页…]  无页参数则列出有框变化的页（位移>4px 或格数变）；
有页参数则出图 /home/user/work/rcmp/<册>_<页>.jpg：旧红新绿，只画变化的列所在区域，叠框一律 W−x（x_page 镜像）。"""
import json, sys, os
from PIL import Image, ImageDraw
v, old, new = sys.argv[1:4]; pages = [int(x) for x in sys.argv[4:]]
def load(root, p):
    f = f'{root}/{v}/cell_shrink/p{p:04d}.json'
    if not os.path.exists(f): return {}
    d = json.load(open(f))['char_index']
    return {c['id']: c['bbox_page'] for col in d['columns'] for c in col['chars']}
def pagelist(root):
    return sorted(int(x[1:5]) for x in os.listdir(f'{root}/{v}/cell_shrink') if x.startswith('p') and x.endswith('.json'))
if not pages:
    out = []
    for p in pagelist(new):
        a, b = load(old, p), load(new, p)
        n = sum(1 for k in set(a) | set(b) if k not in a or k not in b or max(abs(x - y) for x, y in zip(a[k], b[k])) > 4)
        if n: out.append((p, n))
    print(out); sys.exit()
os.makedirs('/home/user/work/rcmp', exist_ok=True)
for p in pages:
    a, b = load(old, p), load(new, p)
    im = Image.open(f'data_full/{v}/{p}.png').convert('RGB'); W, H = im.size; dr = ImageDraw.Draw(im)
    ch = [k for k in set(a) | set(b) if k not in a or k not in b or max(abs(x - y) for x, y in zip(a[k], b[k])) > 4]
    xs = []
    for k, col, bb in [(k, 'red', a.get(k)) for k in a] + [(k, 'lime', b.get(k)) for k in b]:
        if k in ch and bb:
            dr.rectangle([W - bb[2], bb[1], W - bb[0], bb[3]], outline=col, width=3); xs += [W - bb[2], W - bb[0]]
    if xs:
        x0, x1 = max(0, int(min(xs)) - 60), min(W, int(max(xs)) + 60)
        y0 = 0; im.crop((x0, y0, x1, H)).save(f'/home/user/work/rcmp/{v}_{p}.jpg', quality=70)
    print(p, len(ch), 'changed')
