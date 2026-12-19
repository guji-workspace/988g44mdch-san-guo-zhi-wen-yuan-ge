#!/usr/bin/env python3
"""整页叠框图：ov_page.py <册> <包根> 页…  画 cell_shrink 全部格框（W−x），输出 /home/user/work/ov/<册>_<页>.jpg（半尺寸）"""
import json, sys, os
from PIL import Image, ImageDraw
v, root = sys.argv[1:3]
os.makedirs('/home/user/work/ov', exist_ok=True)
for p in [int(x) for x in sys.argv[3:]]:
    d = json.load(open(f'{root}/{v}/cell_shrink/p{p:04d}.json'))['char_index']
    im = Image.open(f'data_full/{v}/{p}.png').convert('RGB'); W, H = im.size; dr = ImageDraw.Draw(im)
    for col in d['columns']:
        for c in col['chars']:
            b = c['bbox_page']; dr.rectangle([W - b[2], b[1], W - b[0], b[3]], outline=(255, 0, 0) if c.get('sub') else (0, 160, 0), width=3)
    im.resize((W // 2, H // 2)).save(f'/home/user/work/ov/{v}_{p}.jpg', quality=70)
