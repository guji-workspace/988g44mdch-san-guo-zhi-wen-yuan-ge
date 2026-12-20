#!/usr/bin/env python3
"""卷首页/名单页「字形模板 DP 对位」原型（三国志线 12-20）。

用法（要 manager 运行时的 python，cv 已装进去）：
  tpl_dp.py <册> <页> <列,列…> <输出目录> [--pack <main 包根，缺省 /home/user/work/prod_new>]

做法：
 1. 参校本（殆知阁，roster_segment.page_ref_lines）给出每列的字串 → 格数固定为字数；
 2. 本列取页图墨（<128），去印泥斑点（roster_segment.prepare + drop_stain_specks）；
 3. 每个参校字从本册已放行/人裁的同字格里取最多 K 个样本做模板（紧外框→32×32→糊→去均值）；
 4. 在列的 y 轴上做 DP：边界 y0<y1<…<yn（步长 STEP px），每段长度限 0.75–1.5em，
    段代价 = 1 − max(模板 NCC) + 宽高比差 + 长度偏离 1em 的小罚；列首列尾外的残墨加罚；
 5. 输出：每格紧外框（页图坐标）、段代价、与现状（main 包 cell_shrink）对比的叠框图。
不写库、不改 cv；落点（手工格 seg pin 或 cv 步）等方案定了再做。"""
import json, sys, os, glob, random, collections, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from open_guji_cv.impl.wenben import roster_segment as RS

BASE = '/home/user/988g44mdch-san-guo-zhi-wen-yuan-ge'
DH = '/home/user/work/dh2/main/988g44mdch'
STEP = 4
S = 32
K = 6


def load_page(v, p):
    return np.array(Image.open(f'{BASE}/data_full/{v}/{p}.png').convert('L'))


def main_cols(pack, v, p):
    d = json.load(open(f'{pack}/{v}/cell_shrink/p{p:04d}.json'))['char_index']
    return {c['col']: c['chars'] for c in d['columns']}


def norm_crop(m):
    """二值墨块 → 紧外框 → S×S → 糊 → 去均值单位化。返回 (向量, 宽高比) 或 None。"""
    ys, xs = np.nonzero(m)
    if len(ys) < 20:
        return None
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    c = m[y0:y1, x0:x1].astype(np.float32)
    h, w = c.shape
    im = Image.fromarray((c * 255).astype(np.uint8)).resize((S, S), Image.BILINEAR)
    a = ndi.gaussian_filter(np.asarray(im, np.float32) / 255, 1.2)
    a = a - a.mean()
    n = np.linalg.norm(a)
    if n < 1e-6:
        return None
    return (a / n).ravel(), h / max(w, 1)


_inst = None
def instances():
    global _inst
    if _inst is None:
        _inst = collections.defaultdict(list)
        for l in open(f'{DH}/output/glyph_store/instances/v2.jsonl'):
            r = json.loads(l)
            iid = r['instance_id']
            if re.search(r'[ab]$', iid) or not r.get('label'):
                continue
            _inst[r['label']].append((r['label_status'] != 'human', iid[3:]))
    return _inst


_cs = {}
def cell_index(pack, v, p):
    k = (v, p)
    if k not in _cs:
        try:
            d = json.load(open(f'{pack}/{v}/cell_shrink/p{p:04d}.json'))['char_index']
            _cs[k] = {c['id']: c for col in d['columns'] for c in col['chars']}
        except Exception:
            _cs[k] = {}
    return _cs[k]


def templates(ch, pack, excl, rng, pages_img={}):
    cand = sorted(instances().get(ch, []))
    rng.shuffle(cand)
    cand.sort(key=lambda t: t[0])            # 人裁优先
    out = []
    seen = set()
    for _, cid in cand:
        v, p, c, i = cid.split(':')
        if (v, int(p)) in excl or (v, p, c) in seen:
            continue
        cc = cell_index(pack, v, int(p)).get(cid)
        if not cc or 'seal_region' in cc.get('flags', []) or cc.get('ink_ratio', 0) < 0.12 or cc.get('cell_type') != 'char':
            continue
        key = (v, int(p))
        if key not in pages_img:
            if len(pages_img) > 12:
                pages_img.clear()
            pages_img[key] = load_page(v, int(p))
        g = pages_img[key]
        H, W = g.shape
        x0, y0, x1, y1 = cc['bbox_page']
        ink = g[max(0, int(y0)):int(y1), max(0, int(W - x1)):int(W - x0)] < 128
        r = norm_crop(ink)
        if r:
            out.append(r)
            seen.add((v, p, c))
        if len(out) >= K:
            break
    return out


def dp_column(ink, chars, em, tmpl, lo=0.55, hi=1.5, gmax=0.9, ovl=0.15,
              lam_len=0.10, lam_asp=0.08, lam_gap=0.35, lam_end=0.04, lam_ov=1.5):
    """每字取一个墨窗 [a,b)，窗长 lo–hi em，相邻窗间隙 ≤ gmax em、重叠 ≤ ovl em（间隙里的墨按量罚，防把印泥斑吞进字里）。"""
    H, W = ink.shape
    n = len(chars)
    cum = np.concatenate([[0], np.cumsum(ink.sum(1).astype(np.float64))])
    unit = 0.25 * em * em
    P = np.arange(0, H - 8, STEP)
    lens = np.arange(int(lo * em / STEP), int(hi * em / STEP) + 1) * STEP
    npos, nl = len(P), len(lens)
    vec = np.zeros((npos, nl, S * S), np.float32); asp = np.zeros((npos, nl), np.float32); ok = np.zeros((npos, nl), bool)
    for a, y0 in enumerate(P):
        for b, L in enumerate(lens):
            r = norm_crop(ink[y0:min(H, y0 + L)])
            if r:
                vec[a, b], asp[a, b] = r[0], r[1]; ok[a, b] = True
    cost = {}
    for ch in set(chars):
        T = tmpl.get(ch)
        if not T:
            cost[ch] = np.full((npos, nl), 0.8, np.float32); continue
        tv = np.stack([t[0] for t in T]); ta = np.array([t[1] for t in T])
        sim = vec.reshape(-1, S * S) @ tv.T
        ap = np.abs(np.log(np.maximum(asp.reshape(-1, 1), 1e-3) / ta[None, :])) * lam_asp
        c = (1 - sim + ap).min(1).reshape(npos, nl); c[~ok] = 5.0
        cost[ch] = c.astype(np.float32)
    lp = lam_len * np.abs(lens / em - 1.0)[None, :]
    NE = npos + int(lens.max() // STEP) + 3
    INF = 1e9
    cy = lambda k: cum[min(H, max(0, k * STEP))]
    prev = np.full(NE, INF)
    bk_e = []; bk_a = []
    gw = int(gmax * em / STEP); ow = int(ovl * em / STEP)
    for i in range(1, n + 1):
        m = np.full(npos, INF); me = np.zeros(npos, np.int32)
        for a in range(npos):
            if i == 1:
                m[a] = lam_end * cy(a) / unit; continue
            lo_e, hi_e = max(0, a - gw), a + ow
            es = np.arange(lo_e, hi_e + 1)
            pv = prev[es]
            gapink = np.where(es <= a, np.array([cy(a) - cy(e) for e in es]) / unit * lam_gap, (es - a) * STEP / em * lam_ov)
            tot = pv + gapink
            j = int(np.argmin(tot)); m[a] = tot[j]; me[a] = es[j]
        cur = np.full(NE, INF); ca = np.zeros(NE, np.int32)
        c = cost[chars[i - 1]] + lp
        for b in range(nl):
            e = np.arange(npos) + lens[b] // STEP
            v = m + c[:, b]
            for a in range(npos):
                if v[a] < cur[e[a]]:
                    cur[e[a]] = v[a]; ca[e[a]] = a
        bk_e.append(me); bk_a.append(ca); prev = cur
    tail = np.array([lam_end * (cum[H] - cy(e)) / unit for e in range(NE)])
    e = int(np.argmin(prev + tail)); best = prev[e] + tail[e]
    cuts = []
    for i in range(n, 0, -1):
        a = int(bk_a[i - 1][e]); cuts.append((a * STEP, e * STEP)); e = int(bk_e[i - 1][a]) if i > 1 else 0
    cuts = cuts[::-1]
    return cuts, best / n


def run(v, p, cols, out, pack):
    os.makedirs(out, exist_ok=True)
    W = None
    g = load_page(v, p); H, W = g.shape
    refs = RS.page_ref_lines(f'{DH}/corpus/daizhige', f'{DH}/corpus/page_pins.jsonl', v, p)
    mc = main_cols(pack, v, p)
    em = float(np.median([c['bbox_page'][3] - c['bbox_page'][1] for col in (6, 7, 8) for c in mc.get(col, []) if c.get('cell_type') == 'char'] or [130]))
    rng = random.Random(7)
    res = {}
    for col in cols:
        chars = [ch for ch in RS._norm(refs[col])] if refs else []
        if not chars:
            continue
        def xr(cc):
            ch_ = [c for c in mc.get(cc, []) if c.get('cell_type') == 'char' and 'a' not in c['id'][-1:] and 'b' not in c['id'][-1:]]
            if not ch_:
                return None
            return (np.percentile([W - c['bbox_page'][2] for c in ch_], 10) - 6, np.percentile([W - c['bbox_page'][0] for c in ch_], 90) + 6)
        r_ = xr(col)
        if r_ is None:                       # 本列主包里没有格（整列丢了，如 06:9:2）：按左右邻列内插
            a_, b_ = xr(col - 1), xr(col + 1)
            if a_ is None or b_ is None:
                print(v, p, col, '本列和邻列都没有格，跳过'); continue
            r_ = ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)
        x0, x1 = int(r_[0]), int(r_[1])
        x0, x1 = max(0, x0), min(W, x1)
        ink, width = RS.prepare(g[:, x0:x1], None)
        ink = RS.drop_stain_specks(ink, width)
        tmpl = {ch: templates(ch, pack, {(v, p)}, rng) for ch in set(chars)}
        cuts, score = dp_column(ink, chars, em, tmpl)
        boxes = []
        for i, ch in enumerate(chars):
            ya, yb = cuts[i]
            m = ink[ya:yb]
            ys, xs = np.nonzero(m)
            if len(ys):
                boxes.append((ch, x0 + xs.min(), ya + ys.min(), x0 + xs.max() + 1, ya + ys.max() + 1))
            else:
                boxes.append((ch, x0, ya, x1, yb))
        res[col] = dict(score=float(score), boxes=boxes, x=(x0, x1), ntmpl={c: len(t) for c, t in tmpl.items() if len(t) < 3})
        print(v, p, col, ''.join(chars), 'score %.3f' % score, 'low-tmpl', res[col]['ntmpl'], flush=True)
    # 叠框：左现状（绿），右 DP（蓝）
    im = Image.open(f'{BASE}/data_full/{v}/{p}.png').convert('RGB')
    A = im.copy(); B = im.copy(); da, db = ImageDraw.Draw(A), ImageDraw.Draw(B)
    try:
        ft = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 40)
    except Exception:
        ft = None
    for col in cols:
        for c in mc.get(col, []):
            b = c['bbox_page']; da.rectangle([W - b[2], b[1], W - b[0], b[3]], outline=(0, 170, 0), width=3)
        for (ch, a, b_, c_, d) in res.get(col, {}).get('boxes', []):
            db.rectangle([a, b_, c_, d], outline=(0, 60, 255), width=3)
            if ft: db.text((a, b_), ch, fill=(255, 0, 0), font=ft)
    y1 = int(max(max(b[4] for b in r['boxes']) for r in res.values()) + 40) if res else H
    xa = int(min(r['x'][0] for r in res.values())) - 20 if res else 0
    A = A.crop((max(0, xa), 0, W, min(H, y1))); B = B.crop((max(0, xa), 0, W, min(H, y1)))
    w, h = A.size
    C = Image.new('RGB', (w * 2 + 20, h), 'white'); C.paste(A, (0, 0)); C.paste(B, (w + 20, 0))
    C = C.resize((C.size[0] // 2, C.size[1] // 2))
    C.save(f'{out}/{v}-{p}.jpg', quality=80)
    json.dump({str(k): dict(score=r['score'], boxes=r['boxes'], x=r['x']) for k, r in res.items()},
              open(f'{out}/{v}-{p}.json', 'w'), ensure_ascii=False, default=int)


if __name__ == '__main__':
    pack = '/home/user/work/prod_new'
    a = sys.argv[1:]
    if '--pack' in a:
        i = a.index('--pack'); pack = a[i + 1]; del a[i:i + 2]
    v, p, cols, out = a
    run(v, int(p), [int(x) for x in cols.split(',')], out, pack)
