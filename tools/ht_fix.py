#!/usr/bin/env python3
"""三国志线：列首/列尾截字 → 分类并出 seg pin --ys 方案。
用法（书仓根，先 source env.sh）：
  ht_fix.py plan <tsv(册 页 列 which slot h e r)> <outdir>        出每列方案 plan.tsv + 看图 png（框线=新方案，红=原框）
  ht_fix.py write <plan.tsv> [--only 册:页:列,…]                    把 action≠skip 的写成钉（seg pin --ys --write）
分类：取周期 P（该列框高中位数），在首格上方/末格下方 3P 窗内按行墨覆盖（阈值 0.04，≥0.6 视为版框带，到此为止）：
  new   ：上方（下方）紧邻一个周期格内墨延伸 ≥0.55P → 补整格（k 个），邻格边界按周期；
  ext   ：墨延伸 <0.55P 且首/末格的字墨顶到框边 → 仅延框；
  skip  ：夹注列/无法对齐/噪点。
"""
import sys, os, json, subprocess, statistics as st
import numpy as np
from PIL import Image, ImageDraw, ImageFont

mode = sys.argv[1]
F = ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 18)


def draft(sp, d):
    os.makedirs(d, exist_ok=True)
    subprocess.run(['guji', 'seg', 'pin', sp, '-w', '.', '--out', d], capture_output=True)
    return json.load(open(f'{d}/item.json'))['expected']['cells']


def regrid_top(b, ink, P, full):
    """b: 升序边界（页坐标）；ink: 每行墨覆盖。重切顶部若干格；返回新边界或 None。"""
    n = len(b)
    edge = int(b[0]); lim = max(0, int(edge - 3 * P)); y = edge
    while y > lim:
        y -= 1
        if full[y] >= 0.85 and full[max(0, y - 2):y + 3].min() >= 0.8:
            lim = y + 1; break
    hi = int(b[min(6, n - 1)])
    seg = ink[lim:hi]
    m = seg >= 0.03
    runs = []; i = 0; g = max(4, int(0.10 * P))
    idx = np.where(m)[0]
    if len(idx) == 0: return None
    s0 = idx[0]; p0 = idx[0]
    for r in idx[1:]:
        if r - p0 > g:
            runs.append((s0, p0)); s0 = r
        p0 = r
    runs.append((s0, p0))
    ch = []
    for a_, b_ in runs:
        h = b_ - a_ + 1
        if h < max(4, 0.08 * P): continue
        if seg[a_:b_ + 1].max() < 0.10: continue
        a_ += lim; b_ += lim
        n_ = max(1, int(round(h / P))) if h > 1.4 * P else 1
        if n_ > 1:
            step = h / n_
            for k in range(n_): ch.append((a_ + k * step, a_ + (k + 1) * step))
        else: ch.append((a_, b_ + 1))
    if not ch: return None
    # 合并过矮的块（部件分离的字：竹+寺、罒+非 …）
    while True:
        sm = [i for i, (a_, b_) in enumerate(ch) if b_ - a_ < 0.5 * P]
        done = True
        for i in sm:
            cand = []
            if i > 0 and ch[i][1] - ch[i - 1][0] <= 1.45 * P: cand.append((ch[i][0] - ch[i - 1][1], i - 1, i))
            if i + 1 < len(ch) and ch[i + 1][1] - ch[i][0] <= 1.45 * P: cand.append((ch[i + 1][0] - ch[i][1], i, i + 1))
            if cand:
                _, a2, b2 = min(cand)
                ch[a2:b2 + 1] = [(ch[a2][0], ch[b2][1])]
                done = False; break
        if done: break
    cuts = [(ch[i][1] + ch[i + 1][0]) / 2 for i in range(len(ch) - 1)]
    top = max(lim, ch[0][0] - 0.08 * P)
    top = min(top, b[0])
    # 找最先对上的旧边界 j（j>=1）与 cuts 下标 i（新格数 = i+1）
    for j in range(1, min(7, n)):
        for i, ct in enumerate(cuts):
            if abs(ct - b[j]) <= 0.2 * P:
                nxt = (cuts[:i] + b[j:])[0]
                top = max(top, nxt - 1.25 * P)
                new = [top] + cuts[:i] + b[j:]
                ok = all(0.4 * P <= new[k + 1] - new[k] <= 1.6 * P for k in range(min(len(new) - 1, i + 2)))
                return new if ok else None
        # 单块且旧边界 j 在该块底部附近（延框）
    if len(ch) == 1:
        for j in range(1, min(7, n)):
            if abs(ch[0][1] - b[j]) <= 0.2 * P:
                top = max(top, b[j] - 1.25 * P)
                return [top] + b[j:]
    return None


def analyse(v, p, c, which, out):
    sp = f'{v}:{p}:{c}'
    cs = draft(sp, f'{out}/{v}-{p}-{c}')
    if any(x.get('sub') or x['kind'] != 'char' for x in cs):
        return dict(sp=sp, which=which, action='skip', why='夹注/非char格')
    cs = sorted(cs, key=lambda x: x['slot'])
    ys = [cs[0]['y0']] + [x['y1'] for x in cs]
    if any(abs(cs[i]['y1'] - cs[i + 1]['y0']) > 1 for i in range(len(cs) - 1)):
        return dict(sp=sp, which=which, action='skip', why='格不连续')
    rs = json.load(open(f'/home/user/work/prod_new/{v}/row_segment/p{p:04d}.json'))['cells']
    col = [x for x in rs['columns'] if x['col'] == c][0]
    q = col['cells']
    off = q[0]['quad_page'][0][1] - col['boundaries'][0]
    im = Image.open(f'data_full/{v}/{p}.png').convert('L'); W, H = im.size
    xs = [W - pt[0] for x in q for pt in x['quad_page']]
    xa, xb = int(min(xs)), int(max(xs)); wd = xb - xa
    xa2, xb2 = xa + int(wd * .1), xb - int(wd * .1)
    a = np.asarray(im, dtype=np.float32)
    reg = a[:, xa2:xb2]
    bg = np.percentile(reg, 80); dk = np.percentile(reg, 5)
    thr = (bg + dk) / 2 if bg - dk > 40 else dk
    from scipy import ndimage as ndi
    bw = reg < thr
    lab, nl = ndi.label(bw)
    if nl:
        area = ndi.sum(bw, lab, range(1, nl + 1))
        keep = np.concatenate([[False], area >= 60])
        bw = keep[lab]
    ink = bw.mean(axis=1)  # 每行墨覆盖（去掉面积<60 的碎点）
    full = (a[:, xa:xb] < thr).mean(axis=1)  # 全宽覆盖，用于认版框带（≥0.85）
    hs = [x['y1'] - x['y0'] for x in cs]
    P = float(st.median(hs))
    res = dict(sp=sp, which=which, P=P)
    bpage = [y + off for y in ys]
    if which == 'first':
        nb = regrid_top(bpage, ink, P, full)
    else:
        fl = (H - 1)
        nb = regrid_top([fl - y for y in reversed(bpage)], ink[::-1], P, full[::-1])
        if nb is not None: nb = [fl - y for y in reversed(nb)]
    if nb is None:
        res.update(action='skip', why='无匹配边界/无需改'); return res
    nb = [round(y - off) for y in nb]
    if nb == [round(y) for y in ys]:
        res.update(action='skip', why='无变化'); return res
    ncell = len(nb) - len(ys)
    res.update(action=('new%d' % ncell if ncell > 0 else ('ext' if ncell == 0 else 'merge%d' % -ncell)), ys=nb, e=int(abs(nb[0] - ys[0]) if which == 'first' else abs(nb[-1] - ys[-1])))
    edge = (ys[0] if which == 'first' else ys[-1]) + off
    # 看图
    ya = int((edge - 1.6 * P) if which == 'first' else (edge - 2.2 * P)); yb = int((edge + 2.2 * P) if which == 'first' else (edge + 1.6 * P))
    ya = max(0, ya); yb = min(H, yb)
    t = Image.open(f'data_full/{v}/{p}.png').convert('RGB').crop((xa - 8, ya, xb + 8, yb)); dr = ImageDraw.Draw(t)
    for y in ys:
        dr.line([(0, y + off - ya), (t.width, y + off - ya)], fill=(220, 0, 0), width=2)
    for y in res['ys']:
        dr.line([(0, y + off - ya), (t.width, y + off - ya)], fill=(0, 160, 0), width=2)
    tl = Image.new('RGB', (t.width, t.height + 22), 'white'); tl.paste(t, (0, 22))
    ImageDraw.Draw(tl).text((2, 0), f'{sp} {which[0]} {res["action"]} e{res["e"]}', fill=(0, 0, 255), font=F)
    res['img'] = tl
    return res


if mode == 'plan':
    tsv, out = sys.argv[2], sys.argv[3]; os.makedirs(out, exist_ok=True)
    rows = []; tiles = []
    for l in open(tsv).read().split('\n'):
        if not l: continue
        v, p, c, w = l.split('\t')[:4]
        try:
            r = analyse(v, int(p), int(c), w, out)
        except Exception as ex:
            r = dict(sp=f'{v}:{p}:{c}', which=w, action='skip', why='ERR ' + str(ex)[:60])
        im = r.pop('img', None)
        rows.append(r)
        if im is not None: tiles.append((r['sp'], im))
        print(r['sp'], w, r.get('action'), r.get('e', ''), r.get('why', ''), flush=True)
    json.dump(rows, open(f'{out}/plan.json', 'w'), ensure_ascii=False)
    # 拼图：每 8 张一页
    for i in range(0, len(tiles), 8):
        ch = [t for _, t in tiles[i:i + 8]]
        Hh = max(t.height for t in ch); M = Image.new('RGB', (sum(t.width + 6 for t in ch), Hh), 'white'); x = 0
        for t in ch: M.paste(t, (x, 0)); x += t.width + 6
        M.save(f'{out}/m{i // 8:02d}.png')
elif mode == 'write':
    plan = json.load(open(sys.argv[2] + '/plan.json'))
    only = None
    if '--only' in sys.argv: only = set(sys.argv[sys.argv.index('--only') + 1].split(','))
    skip = set()
    if '--skip' in sys.argv: skip = set(sys.argv[sys.argv.index('--skip') + 1].split(','))
    forceext = set(sys.argv[sys.argv.index('--forceext') + 1].split(',')) if '--forceext' in sys.argv else set()
    mergelast = set(sys.argv[sys.argv.index('--mergelast') + 1].split(',')) if '--mergelast' in sys.argv else set()
    # 同一列可能首尾各一条：合并 ys 不支持，则以先到者为准并报
    done = {}
    for r in plan:
        if r['action'] == 'skip' or r['sp'] in skip: continue
        if only and r['sp'] not in only: continue
        if r['sp'] in done: print('同列首尾都有，需手工合并', r['sp']); continue
        done[r['sp']] = 1
        cs0 = draft(r['sp'], f'{sys.argv[2]}/w-' + r['sp'].replace(':', '-'))
        ys0 = [cs0[0]['y0']] + [x['y1'] for x in sorted(cs0, key=lambda x: x['slot'])]
        if r['sp'] in forceext:
            r = dict(r); r['action'] = 'ext*'
            r['ys'] = [r['ys'][0]] + ys0[1:] if r['which'] == 'first' else ys0[:-1] + [r['ys'][-1]]
        elif r['sp'] in mergelast:
            r = dict(r); r['action'] = 'mergelast'
            r['ys'] = ys0[:-2] + [r['ys'][-1]]
        r['ys'] = [max(0, y) for y in r['ys']]
        cmd = ['guji', 'seg', 'pin', r['sp'], '--ys', ','.join(map(str, r['ys'])), '-w', '.', '--write', '--why',
               f'列{"首" if r["which"]=="first" else "尾"}截字 {r["action"]}（e={r["e"]}px，三国志线 12-20）']
        q = subprocess.run(cmd, capture_output=True, text=True)
        print(r['sp'], r['action'], 'OK' if q.returncode == 0 else 'ERR ' + (q.stdout + q.stderr)[-200:], flush=True)
