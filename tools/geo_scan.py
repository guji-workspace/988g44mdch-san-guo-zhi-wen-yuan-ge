#!/usr/bin/env python3
"""放行格几何检测（新判据，不看图像，只读包里 cell_shrink）：geo_scan.py <册> <包根> <out.tsv>
对每列的正文格（无 sub）与夹注格（a/b）各自按列内中位数取参照，标出：
 TALL  格高 > 1.5×列内同类中位（疑两字并框/带进邻字）
 SHORT 格高 < 0.55×中位 且 非扁字（疑切碎/截字）；扁字「一二三十」靠 ink 宽高比放过：宽 > 1.4×高 不标
 BLANK ink_ratio < 0.012（疑空框/杂墨）
 OVLP  与同列上一格重叠高度 > 0.3×较矮者（疑重叠/带入邻字）
 NARROW 格宽 < 0.45×列内中位宽 且 高 > 0.8×中位（疑截去半边）
输出每格一行：册 页 列 id sub flags h med ratio ink"""
import json, sys, os, statistics as st
v, root, out = sys.argv[1:4]
fo = open(out, 'w'); fo.write('vol\tpage\tcol\tid\tsub\tflags\th\tmed\tink\n')
d = f'{root}/{v}/cell_shrink'; n = 0; nf = 0
for fn in sorted(os.listdir(d)):
    if not (fn.startswith('p') and fn.endswith('.json')): continue
    p = int(fn[1:5]); ci = json.load(open(f'{d}/{fn}')).get('char_index', {})
    for col in ci.get('columns', []):
        chars = [c for c in col['chars'] if c.get('bbox_page')]
        for sub in (False, True):
            grp = [c for c in chars if bool(c.get('sub')) == sub]
            if len(grp) < 3: continue
            hs = [c['bbox_page'][3] - c['bbox_page'][1] for c in grp]; ws = [c['bbox_page'][2] - c['bbox_page'][0] for c in grp]
            mh, mw = st.median(hs), st.median(ws)
            grp2 = sorted(grp, key=lambda c: (c['bbox_page'][1], c['bbox_page'][0]))
            for i, c in enumerate(grp2):
                b = c['bbox_page']; h = b[3] - b[1]; w = b[2] - b[0]; fl = []
                n += 1
                if h > 1.5 * mh: fl.append('TALL')
                if h < 0.55 * mh and w < 1.4 * h: fl.append('SHORT')
                if c.get('ink_ratio', 1) < 0.012: fl.append('BLANK')
                if w < 0.45 * mw and h > 0.8 * mh: fl.append('NARROW')
                if i and sub is False:
                    pb = grp2[i - 1]['bbox_page']; ov = pb[3] - b[1]
                    if ov > 0.3 * min(h, pb[3] - pb[1]): fl.append('OVLP')
                if fl:
                    nf += 1; fo.write('\t'.join(map(str, [v, p, col.get('col', ''), c['id'], 'ab' if sub else '', ','.join(fl), round(h), round(mh), round(c.get('ink_ratio', 0), 3)])) + '\n')
fo.close(); print(v, n, nf)
