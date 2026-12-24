#!/usr/bin/env python3
"""后汉书线（抄汉书02线）：cellq_scan 的 ≥0.8 格 × 线上待审：列出「已放行（不在待审）」的高分格。
用法：cellq_vs_pending.py <册> <cellq.tsv>  → stdout: 页:列:格 分数 [foreign/trunc/merge/split最大项]"""
import csv, json, os, sys, urllib.request
v, f = sys.argv[1], sys.argv[2]
# 12-24 起读 Worker pending-doc（别再打网站 /api/pending）；令牌来自 gsecrets export（GUJI_DATA_TOKEN_READ），不打印
req = urllib.request.Request('https://data.open-guji.com/v1/web/pending-doc?book=988g44mdch&vol=%s' % v,
                             headers={'Authorization': 'Bearer ' + os.environ['GUJI_DATA_TOKEN_READ'], 'x-guji-src': '三国志线/cq_vs_pending'})
doc = json.load(urllib.request.urlopen(req))
pend = {x['cell'] for x in doc['cells']} if doc.get('found') else set()   # 无待审的章返回 {"found": false}
tot = 0; out = []
for r in csv.DictReader(open(f), delimiter='\t'):
    tot += 1
    cid = '%s:%s:%s%s' % (r['page'], r['col'], r['slot'], r['sub'] or '')
    k = max(('foreign', 'trunc', 'merge', 'split'), key=lambda a: float(r[a]))
    out.append((cid, r['max'], k, cid in pend, r['manual']))
rel = [o for o in out if not o[3]]
print('册%s 高分格 %d，已在待审 %d，已放行 %d' % (v, tot, tot - len(rel), len(rel)), file=sys.stderr)
for o in rel: print(v, *o[:3], sep='\t')
