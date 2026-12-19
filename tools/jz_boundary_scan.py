#!/usr/bin/env python3
"""T3 夹注/大字交界检测（数据层，几何判据，不判字）。

用法：jz_boundary_scan.py <册> [--pages 1,2] [--out /home/user/jz_out/<册>.tsv]
读 products/<册>/row_segment/pNNNN.json 的主切法 columns 与 data_full/<册>/<页>.png，叠框坐标一律 W−x。

判据 R1（大字格里其实是并排两个小字，应为夹注 a/b）：
  - 格 kind=char，且上一格或下一格（跳过 blank）是 jiazhu_a/jiazhu_b（紧邻夹注段）；
  - 格内墨（二值）按列方向投影分成 2 簇：每簇宽 ≤ 0.58 格宽，两簇间缝 ≥ 0.06 格宽，
    两簇墨量都 ≥ 总墨的 25%，且每簇高 ≥ 0.35 格高；整格墨宽 ≥ 0.75 格宽（并排撑满）。
判据 R2（夹注末行只有一个字、居中被切成 a/b）与 R3（夹注行只有一半有墨）另扫，先只记数。
"""
import json, os, sys, glob, argparse
import numpy as np
from PIL import Image

GAPMIN = float(os.environ.get('JZ_GAPMIN', '0.12')); SPANMAX = float(os.environ.get('JZ_SPANMAX', '0.90'))

def binar(im):
    g = np.asarray(im.convert('L'), dtype=np.uint8)
    # Otsu
    hist = np.bincount(g.ravel(), minlength=256).astype(float); tot = g.size
    sum_all = (np.arange(256) * hist).sum(); wb = 0; sb = 0; best = (0, 128)
    for t in range(256):
        wb += hist[t]
        if wb == 0: continue
        wf = tot - wb
        if wf == 0: break
        sb += t * hist[t]
        mb = sb / wb; mf = (sum_all - sb) / wf
        v = wb * wf * (mb - mf) ** 2
        if v > best[0]: best = (v, t)
    return g <= best[1]

def cell_box(c, W):
    q = c['quad_page']; xs = [W - p[0] for p in q]; ys = [p[1] for p in q]
    return min(xs), min(ys), max(xs), max(ys)

def clusters(prof, min_gap):
    """一维投影 → 墨簇 [(a,b)]，间隙 < min_gap 的并起来。"""
    idx = np.nonzero(prof > 0)[0]
    if len(idx) == 0: return []
    out = []; s = idx[0]; p = idx[0]
    for i in idx[1:]:
        if i - p > min_gap: out.append((s, p)); s = i
        p = i
    out.append((s, p)); return out

def r1(ink, x0, y0, x1, y1):
    sub = ink[int(y0):int(y1), int(x0):int(x1)]
    h, w = sub.shape
    if h < 20 or w < 20: return None
    # 去掉贴边的竖线（版框/界行）：左右各 3% 不看
    m = int(w * 0.03); sub = sub[:, m:w - m]; w2 = sub.shape[1]
    colp = sub.sum(axis=0)
    cl = clusters(colp, max(2, int(w * 0.04)))
    cl = [c for c in cl if colp[c[0]:c[1] + 1].sum() >= 0.05 * colp.sum()]
    if len(cl) != 2: return None
    (a0, a1), (b0, b1) = cl
    wa, wb_ = a1 - a0 + 1, b1 - b0 + 1
    gap = b0 - a1 - 1
    tot = colp.sum(); ia = colp[a0:a1 + 1].sum() / tot; ib = colp[b0:b1 + 1].sum() / tot
    span = (b1 - a0 + 1) / w
    ha = np.nonzero(sub[:, a0:a1 + 1].sum(axis=1) > 0)[0]; hb = np.nonzero(sub[:, b0:b1 + 1].sum(axis=1) > 0)[0]
    hha = (ha.max() - ha.min() + 1) / h if len(ha) else 0; hhb = (hb.max() - hb.min() + 1) / h if len(hb) else 0
    ok = (wa <= 0.58 * w and wb_ <= 0.58 * w and gap >= GAPMIN * w and ia >= .25 and ib >= .25
          and hha >= .35 and hhb >= .35 and .70 <= span <= SPANMAX)
    return dict(ok=ok, wa=round(wa / w, 2), wb=round(wb_ / w, 2), gap=round(gap / w, 2), ia=round(ia, 2), ib=round(ib, 2), ha=round(hha, 2), hb=round(hhb, 2), span=round(span, 2))

def scan_page(ws, vol, page):
    d = json.load(open(f'{ws}/products/{vol}/row_segment/p{page:04d}.json'))['cells']
    im = Image.open(f'{ws}/data_full/{vol}/{page}.png'); W = im.size[0]
    ink = binar(im)
    hits = []
    for col in d['columns']:
        cs = col['cells']
        # 按 order 排好
        cs = sorted(cs, key=lambda c: (c['order'] if 'order' in c else 0))
        kinds = [c['kind'] for c in cs]
        for i, c in enumerate(cs):
            if c['kind'] != 'char': continue
            near = False
            for j in (i - 1, i + 1):
                k = j
                while 0 <= k < len(cs) and cs[k]['kind'] == 'blank': k += 1 if j > i else -1
                if 0 <= k < len(cs) and cs[k]['kind'] in ('jiazhu_a', 'jiazhu_b'): near = True
            if not near: continue
            x0, y0, x1, y1 = cell_box(c, W)
            r = r1(ink, x0, y0, x1, y1)
            if r and r['ok']:
                hits.append(dict(vol=vol, page=page, col=col['col'], pos=c['pos'], order=c.get('order'), **r))
    return hits

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('vol'); ap.add_argument('--pages'); ap.add_argument('--ws', default=os.environ.get('GUJI_WORKSPACE', '.')); ap.add_argument('--out')
    a = ap.parse_args()
    pages = ([int(x) for x in a.pages.split(',')] if a.pages else
             sorted(int(os.path.basename(f)[1:5]) for f in glob.glob(f'{a.ws}/products/{a.vol}/row_segment/p*.json')))
    allh = []
    for p in pages:
        try: allh += scan_page(a.ws, a.vol, p)
        except FileNotFoundError: continue
    keys = ['vol', 'page', 'col', 'pos', 'order', 'wa', 'wb', 'gap', 'ia', 'ib', 'ha', 'hb', 'span']
    lines = ['\t'.join(keys)] + ['\t'.join(str(h[k]) for k in keys) for h in allh]
    if a.out:
        os.makedirs(os.path.dirname(a.out), exist_ok=True); open(a.out, 'w').write('\n'.join(lines) + '\n')
    print(f'{a.vol}: {len(allh)} hits / {len(pages)} pages')
    print('\n'.join(lines[:30]))
