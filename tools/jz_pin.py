#!/usr/bin/env python3
"""把 R1 命中格钉成夹注（seg pin --kind 格=jiazhu）。用法: jz_pin.py <册> <页:列:pos>… [--write]
先 guji seg pin <册:页:列> 起稿，按 y 重叠找到草稿里对应的大字格号，再带 --kind 号=jiazhu 起稿（--write 才写）。
需要 products/<册>、data_full/<册> 已取。"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
import jz_boundary_scan as S
ws = os.environ.get('GUJI_WORKSPACE', '.')
args = [a for a in sys.argv[1:] if not a.startswith('--')]; write = '--write' in sys.argv
vol, specs = args[0], args[1:]
from PIL import Image

def guji(*a):
    return subprocess.run(['guji', *a, '-w', ws], capture_output=True, text=True)

for spec in specs:
    page, col, pos = [int(x) for x in spec.split(':')]
    d = json.load(open(f'{ws}/products/{vol}/row_segment/p{page:04d}.json'))['cells']
    W = Image.open(f'{ws}/data_full/{vol}/{page}.png').size[0]
    c = [x for x in d['columns'] if x['col'] == col][0]
    tg = [x for x in c['cells'] if x['pos'] == pos and x['kind'] == 'char'][0]
    ty0, ty1 = S.cell_box(tg, W)[1], S.cell_box(tg, W)[3]
    out = tempfile.mkdtemp()
    r = guji('seg', 'pin', f'{vol}:{page}:{col}', '--out', out)
    item = json.load(open(f'{out}/item.json'))
    cells = item['expected']['cells']
    # y 偏移：草稿首个非空格 y0 与产物首个非空格对应
    nb = [x for x in sorted(c['cells'], key=lambda x: x['order']) if x['kind'] != 'blank']
    first_pack = min(S.cell_box(x, W)[1] for x in nb)
    first_draft = min(x['y0'] for x in cells if x['kind'] != 'blank')
    off = first_pack - first_draft
    best = None
    for x in cells:
        if x['kind'] != 'char': continue
        a, b = x['y0'] + off, x['y1'] + off
        ov = max(0, min(b, ty1) - max(a, ty0)) / (ty1 - ty0)
        if ov > 0.5 and (best is None or ov > best[0]): best = (ov, x['slot'])
    if not best:
        print(spec, 'NO SLOT'); continue
    slot = best[1]
    cmd = ['seg', 'pin', f'{vol}:{page}:{col}', '--kind', f'{slot}=jiazhu']
    if write: cmd += ['--write', '--why', 'T3 夹注与大字交界：大字格里其实是并排两小字（几何判据 R1，叠框图已看），改夹注 a/b']
    else: cmd += ['--out', f'/home/user/jz_out/pin_{vol}_{page}_{col}']
    r = guji(*cmd)
    print(spec, 'slot', slot, 'ov', round(best[0], 2), (r.stdout.strip().splitlines() or [''])[-1][:120], r.stderr.strip()[-200:])
