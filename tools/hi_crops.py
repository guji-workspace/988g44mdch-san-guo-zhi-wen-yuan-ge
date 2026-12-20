#!/usr/bin/env python3
"""放行格切分核对图：hi_crops.py <seg_suspect.tsv> <类> <输出目录> [每张格数=12]
每格裁本列目标格±4 格的竖条，叠 cell_shrink 字框（W−x；红=目标格，绿=本列别的字，橙=夹注），多格拼一张。读 /home/user/work/rp/<册>/cell_shrink、data_full。"""
import json, sys, os
from PIL import Image, ImageDraw
tsv, cls, out = sys.argv[1:4]; per = int(sys.argv[4]) if len(sys.argv) > 4 else 12
os.makedirs(out, exist_ok=True)
base = os.environ.get('BASE', '/home/user/988g44mdch-san-guo-zhi-wen-yuan-ge'); rp = os.environ.get('RP', '/home/user/work/rp')
rows = [l.rstrip('\n').split('\t') for l in open(tsv)][1:]
rows = [r for r in rows if r[2] == cls]
tiles, idx = [], []
cache = {}
for r in rows:
    v, cid = r[0], r[1]; p, ci = [int(x) for x in cid.split(':')[:2]]
    k = (v, p)
    if k not in cache:
        cache = {k: (Image.open(f'{base}/data_full/{v}/{p}.png').convert('RGB'), json.load(open(f'{rp}/{v}/cell_shrink/p{p:04d}.json'))['char_index'])}
    im0, d = cache[k]; W, H = im0.size
    col = next((c for c in d['columns'] if c['col'] == ci), None)
    if not col: continue
    tid = f'{v}:{cid}'
    ch = col['chars']; ti = next((i for i, c in enumerate(ch) if c['id'] == tid), None)
    if ti is None: continue
    lo, hi = max(0, ti - 4), min(len(ch), ti + 5)
    im = im0.copy(); dr = ImageDraw.Draw(im)
    xs, ys = [], []
    for i in range(lo, hi):
        c = ch[i]; b = c['bbox_page']; box = [W - b[2], b[1], W - b[0], b[3]]
        col_ = (255, 0, 0) if i == ti else ((255, 140, 0) if c.get('sub') else (0, 170, 0))
        dr.rectangle(box, outline=col_, width=4 if i == ti else 2); xs += [box[0], box[2]]; ys += [box[1], box[3]]
    x0, x1 = max(0, min(xs) - 40), min(W, max(xs) + 40); y0, y1 = max(0, min(ys) - 30), min(H, max(ys) + 30)
    t = im.crop((x0, y0, x1, y1)); s = 420 / max(1, t.size[1]); t = t.resize((max(1, int(t.size[0] * s)), 420))
    tl = Image.new('RGB', (max(t.size[0], 150), 440), 'white'); tl.paste(t, (0, 20)); ImageDraw.Draw(tl).text((3, 4), f'{v}:{cid} cq{r[3]}', fill=(0, 0, 0))
    tiles.append(tl); idx.append(f'{v}\t{cid}\t{r[3]}')
for i in range(0, len(tiles), per):
    g = tiles[i:i + per]; w = sum(t.size[0] + 8 for t in g)
    m = Image.new('RGB', (w, 440), 'white'); x = 0
    for t in g: m.paste(t, (x, 0)); x += t.size[0] + 8
    m.save(f'{out}/s{i // per:02d}.png'); 
open(f'{out}/index.tsv', 'w').write('\n'.join(idx))
print(len(tiles), 'tiles')
