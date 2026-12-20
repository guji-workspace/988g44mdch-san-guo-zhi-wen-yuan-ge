#!/usr/bin/env python3
"""成片列代表页叠框图：bigcol_pages.py <seg_suspect.tsv> <big_cols.json> <输出目录> [每册页数=1]
整页（W−x），绿=本页全部格，红粗=待审池里切分类（P-SEG/P-MISS）且属成片列的格；半尺寸，三页拼一张。"""
import csv, json, sys, os, collections
from PIL import Image, ImageDraw
tsv, bj, out = sys.argv[1:4]; per = int(sys.argv[4]) if len(sys.argv) > 4 else 1
os.makedirs(out, exist_ok=True)
base = '/home/user/988g44mdch-san-guo-zhi-wen-yuan-ge'; rp = '/home/user/work/rp'
big = json.load(open(bj))
flag = collections.defaultdict(set)
for r in csv.DictReader(open(tsv), delimiter='\t'):
    if r['class'] in ('P-SEG', 'P-MISS'):
        p, c, s = r['cell'].split(':'); k = f"{r['vol']}:{p}"
        if k in big and int(c) in [x[0] for x in big[k]]: flag[k].add(f"{r['vol']}:{r['cell']}")
byv = collections.defaultdict(list)
for k in big: byv[k.split(':')[0]].append(k)
pick = []
for v in sorted(byv):
    ks = sorted(byv[v], key=lambda k: -len(flag[k]))[:per]; pick += ks
if len(sys.argv) > 5: pick = sys.argv[5].split(',')
pre = os.environ.get('PRE', 'c'); tiles = []; idx = open(out + '/index.tsv', 'w'); idx.write('sheet\tvol\tpage\t成片列数\t成片格数\t列号\n')
for k in pick:
    v, p = k.split(':'); p = int(p)
    d = json.load(open(f'{rp}/{v}/cell_shrink/p{p:04d}.json'))['char_index']
    im = Image.open(f'{base}/data_full/{v}/{p}.png').convert('RGB'); W, H = im.size; dr = ImageDraw.Draw(im)
    for col in d['columns']:
        for c in col['chars']:
            b = c['bbox_page']; red = c['id'] in flag[k]
            dr.rectangle([W - b[2], b[1], W - b[0], b[3]], outline=(255, 0, 0) if red else (0, 170, 0), width=5 if red else 2)
    im = im.resize((W // 2, H // 2)); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 330, 22], fill='white'); dr.text((4, 4), f'册{v} 页{p}  红格{len(flag[k])}', fill=(200, 0, 0))
    tiles.append((im, k))
for i in range(0, len(tiles), 3):
    g = tiles[i:i + 3]; H = max(t[0].size[1] for t in g); Wd = sum(t[0].size[0] + 8 for t in g)
    sh = Image.new('RGB', (Wd, H), 'white'); x = 0
    for t, k in g:
        sh.paste(t, (x, 0)); x += t.size[0] + 8
        v, p = k.split(':'); idx.write(f'{pre}{i // 3:02d}\t{v}\t{p}\t{len(big[k])}\t{len(flag[k])}\t{",".join(str(c) for c, n in sorted(big[k]))}\n')
    sh.save(f'{out}/{pre}{i // 3:02d}.jpg', quality=82)
print(len(tiles))
