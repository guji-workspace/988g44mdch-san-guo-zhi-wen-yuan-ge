#!/usr/bin/env python3
"""版心列被当正文切出字 / 版心没分出来 的扫描（只读，用现成产物包）。
用法：python3 tools/banxin_scan.py <包根(含 border_detect/ 与 row_segment/)> [--img <原图目录，内为 页号.png，如 data_full/03>] [--out 表.tsv]
  包根可以是 products/<册>（本机 main 包）或 `guji products pack fetch … --to DIR` 后的 DIR/<册>。
判据（按页）：
  A 版心列有格：border_detect 的 line kind==banxin 的列，row_segment 里该列格数>0（版心应 0 格）。
  B（已弃用，仅留编号）：「整页没有 banxin 列」对正常页也成立（版心常在网外，不进 line_index），不能当判据。
  D/d 魚尾黑块：row_segment 有格的列，在原图上该列窗内有连续 ≥40px 行（去掉上下各 250px 边框）、整行墨占比 >0.45（魚尾黑三角／黑口）——正文列不会有，有就是窗里压到了版心：命中后要叠框看图确认（判据按图不按列号，03:141/151 在 P1 包里 col 8 是真正文、版心是 col 9，不命中；旧 main 包里 col 8 是版心，命中）。
  C 外缘窄列有格：首／末列宽 <0.75×中位列宽且有格（可能是半列真字，也可能是版心被劈窄），只当线索，需看图。
注意：列号不能跨包直接比（edge_half_first 等页开关会让列号整体 +1）；判断要按 kind 和 x 位置。
输出：每页一行 册 页 判据 说明；末尾给每册汇总。"""
import json, sys, os, glob, statistics
def main():
    root = sys.argv[1]; out = None; imgdir = None
    if '--img' in sys.argv: imgdir = sys.argv[sys.argv.index('--img') + 1]
    if '--out' in sys.argv: out = sys.argv[sys.argv.index('--out') + 1]
    rows = []; npages = 0
    for bf in sorted(glob.glob(os.path.join(root, 'border_detect', 'p*.json'))):
        p = os.path.basename(bf)[1:5]
        try:
            b = json.load(open(bf)); lines = (b.get('line_index') or {}).get('lines') or []
        except Exception:
            continue
        if not lines: continue
        npages += 1
        rf = os.path.join(root, 'row_segment', f'p{p}.json')
        ncell = {}; cellq = {}
        if os.path.exists(rf):
            try:
                r = json.load(open(rf))
                ncell = {c['col']: len(c['cells']) for c in r['cells']['columns']}
                cellq = {c['col']: [[(a[0], a[1]) for a in x['quad_page']] for x in c['cells']] for c in r['cells']['columns']}
            except Exception: pass
        kinds = {l['col']: l.get('kind') for l in lines}
        wid = {l['col']: (l.get('x1', 0) - l.get('x0', 0)) for l in lines}
        bcols = [c for c, k in kinds.items() if k == 'banxin']
        hit = [c for c in bcols if ncell.get(c, 0) > 0]
        if hit: rows.append((p, 'A', f'版心列{hit}有格 {[ncell[c] for c in hit]}'))
        if imgdir:
            ip = os.path.join(imgdir, f'{int(p)}.png')
            if os.path.exists(ip):
                import numpy as np
                from PIL import Image
                im = np.array(Image.open(ip).convert('L')) < 128; H, W = im.shape
                for l in lines:
                    c = l['col']
                    if ncell.get(c, 0) == 0 or l.get('kind') == 'banxin': continue
                    xa = max(0, int(W - 1 - l['x1'])); xb = min(W, int(W - 1 - l['x0']))
                    if xb - xa < 20: continue
                    fr = im[250:H - 250, xa:xb].mean(axis=1) > 0.45
                    run = best = 0
                    for v in fr:
                        run = run + 1 if v else 0; best = max(best, run)
                    if best >= 40:
                        dark = 0
                        for q in cellq.get(c, []):
                            xs = [W - 1 - a[0] for a in q]; ys = [a[1] for a in q]
                            x0, x1, y0, y1 = max(0, int(min(xs))), min(W, int(max(xs))), max(0, int(min(ys))), min(H, int(max(ys)))
                            if x1 - x0 > 10 and y1 - y0 > 10 and im[y0:y1, x0:x1].mean() > 0.5: dark += 1
                        # 窗里有魚尾黑块＝该列窗口大半是版心（黑块占窗宽>45%）；是否把版心字切成了格，要叠框看图，dark 只是辅助
                        rows.append((p, 'D', f'列{c}窗内有魚尾黑块（连续 {best}px），格 {ncell[c]}，墨占比>0.5 的格 {dark}；需叠框看图'))
        med = statistics.median(wid.values())
        for c in (min(wid), max(wid)):
            if kinds[c] != 'banxin' and wid[c] < 0.75 * med and ncell.get(c, 0) > 0:
                rows.append((p, 'C', f'外缘列{c}宽 {round(wid[c])}（中位 {round(med)}）格 {ncell[c]}'))
    v = os.path.basename(root.rstrip('/'))
    cnt = {k: sum(1 for r in rows if r[1] == k) for k in 'ABCD'}
    print(f'册 {v}：扫 {npages} 页；A 版心有格 {cnt["A"]}、D 窗内有魚尾黑块 {cnt["D"]}、C 外缘窄列有格 {cnt["C"]}', file=sys.stderr)
    text = ''.join(f'{v}\t{p}\t{k}\t{m}\n' for p, k, m in rows)
    if out: open(out, 'a').write(text)
    else: sys.stdout.write(text)
main()
