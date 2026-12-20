#!/usr/bin/env python3
"""卷首页题署列按参校本字数拟合等距格线（原型）：hdr_fit.py <册> <页> [输出png]
对 row_segment 里带 roster 旗的列：n＝参校本该列字数（roster_segment.page_ref_lines），
列图取 guji seg pin 草稿 overlay（列图坐标），开运算去印泥斑点后，搜 (起点, 间距) 使各格内墨多、格线上墨少。
输出各列拟合格线与叠框图（红＝新格线，蓝＝现 row_segment 格线）。"""
import json, sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
v, p = sys.argv[1], int(sys.argv[2]); out = sys.argv[3] if len(sys.argv) > 3 else f'/home/user/work/hdr/{v}-{p}.png'
os.makedirs(os.path.dirname(out), exist_ok=True)
RT = [d for d in os.listdir('/root/.guji/runtimes') if d.startswith('manager-0.8.29')][0]
PY = f'/root/.guji/runtimes/{RT}/bin/python'
D = '/home/user/work/dh2/main/988g44mdch/corpus/'
ref = json.loads(subprocess.run([PY, '-c', f"import json;from open_guji_cv.impl.wenben import roster_segment as rs;print(json.dumps(rs.page_ref_lines('{D}daizhige','{D}page_pins.jsonl','{v}',{p}),ensure_ascii=False))"], capture_output=True, text=True).stdout or 'null')
rs = json.load(open(f'/home/user/work/rp/{v}/row_segment/p{p:04d}.json'))['cells']['columns']
res = {}; tiles = []
for c in rs:
    if 'roster' not in ' '.join(c.get('flags') or []): continue
    col = c['col']; n = len(ref.get(str(col), '')) if ref else 0
    if not n: continue
    d = f'/home/user/work/hdr/pin/{v}-{p}-{col}'
    if not os.path.exists(d + '/overlay.png'):
        subprocess.run(['guji', 'seg', 'pin', f'{v}:{p}:{col}', '--out', d], capture_output=True)
    try: im = Image.open(d + '/overlay.png').convert('RGB')
    except Exception: continue
    a = np.array(im).astype(int); dark = a.max(axis=2) < 110
    ex0, ex1 = int(c['content_x'][0]) + 22 if False else 22, im.size[0] - 22
    k = 11; op = ndi.binary_opening(dark, structure=np.ones((k, k)))
    prof = op[:, ex0:ex1].sum(axis=1).astype(float)
    ys = np.where(prof > 3)[0]
    if len(ys) < 10: continue
    top, bot = int(ys[0]), int(ys[-1]); H = im.size[1]
    wcol = ex1 - ex0; best = None
    for pitch in np.arange(0.5 * wcol, 1.1 * wcol, 2):
        for y0 in range(max(0, top - 60), top + 60, 3):
            if y0 + n * pitch > H + 40: continue
            b = y0 + pitch * np.arange(n + 1)
            inside = sum(prof[int(b[i] + 8):int(b[i + 1] - 8)].sum() for i in range(n))
            cut = sum(prof[max(0, int(x) - 4):int(x) + 4].sum() for x in b[1:-1])
            s = inside - 3.0 * cut
            if best is None or s > best[0]: best = (s, y0, pitch)
    if not best: continue
    _, y0, pitch = best; b = [round(float(y0 + pitch * i), 1) for i in range(n + 1)]
    old = [round(float(x), 1) for x in c['boundaries']] if c.get('boundaries') else []
    res[col] = {'n': n, 'y0': y0, 'pitch': round(float(pitch), 1), 'bounds': b}
    dr = ImageDraw.Draw(im)
    for y in old: dr.line([(0, y), (12, y)], fill=(0, 0, 255), width=2)
    for y in b: dr.line([(0, y), (im.size[0], y)], fill=(255, 0, 0), width=2)
    dr.text((20, 4), f'{v}:{p}:c{col} n={n}', fill=(0, 120, 0))
    tiles.append(im.crop((0, 0, im.size[0], min(H, int(b[-1]) + 60))))
if tiles:
    Hm = max(t.size[1] for t in tiles); W = sum(t.size[0] + 6 for t in tiles); sh = Image.new('RGB', (W, Hm), 'white'); x = 0
    for t in tiles: sh.paste(t, (x, 0)); x += t.size[0] + 6
    sh = sh.resize((sh.size[0] * 2 // 3, sh.size[1] * 2 // 3)); sh.save(out)
json.dump(res, open(out.replace('.png', '.json'), 'w'), ensure_ascii=False)
print(v, p, list(res))
