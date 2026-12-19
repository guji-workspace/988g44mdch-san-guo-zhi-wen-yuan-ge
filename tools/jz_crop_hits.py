#!/usr/bin/env python3
"""把 R1 命中格叠框裁图（W−x）：红＝大字格，橙／蓝＝夹注 a/b，目标格加粗绿框。用法: jz_crop_hits.py <册> <页:列:pos>…"""
import json, sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import jz_boundary_scan as S
ws = os.environ.get('GUJI_WORKSPACE', '.')
vol = sys.argv[1]
os.makedirs('/home/user/jz_out/crops', exist_ok=True)
for spec in sys.argv[2:]:
    page, col, pos = [int(x) for x in spec.split(':')]
    d = json.load(open(f'{ws}/products/{vol}/row_segment/p{page:04d}.json'))['cells']
    im = Image.open(f'{ws}/data_full/{vol}/{page}.png').convert('RGB'); W = im.size[0]
    c = [x for x in d['columns'] if x['col'] == col][0]
    cs = sorted(c['cells'], key=lambda x: x['order'])
    tgt = [x for x in cs if x['pos'] == pos]
    ty0 = min(S.cell_box(x, W)[1] for x in tgt); ty1 = max(S.cell_box(x, W)[3] for x in tgt)
    dr = ImageDraw.Draw(im)
    for x in cs:
        a, b, cc, dd = S.cell_box(x, W)
        col_ = {'jiazhu_a': 'orange', 'jiazhu_b': 'blue'}.get(x['kind'], 'red')
        w = 5 if x in tgt else 2
        dr.rectangle([a, b, cc, dd], outline='lime' if x in tgt else col_, width=w)
    xs = [v for x in cs for v in (S.cell_box(x, W)[0], S.cell_box(x, W)[2])]
    h = ty1 - ty0
    im.crop((int(min(xs)) - 20, int(max(0, ty0 - 2.2 * h)), int(max(xs)) + 20, int(min(im.size[1], ty1 + 2.2 * h)))).save(f'/home/user/jz_out/crops/{vol}_{page}_{col}_{pos}.png')
print('ok', vol)
