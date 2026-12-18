#!/usr/bin/env python3
"""三国志 少见字快审备料（仿汉书01线 reports/少见字备料）。
读各册中心库待审条目（guji pending ls NN --json -w .）与 pending-stats 的 cells.tsv（取 kind），
只留 lib_missing / lib_unrecognized / lib_sparse_dissent 三类、正文格，按「原因×整理本字」聚类。
用法: rare_prep.py OUTDIR PSDIR_PREFIX   （PSDIR_PREFIX 下有 ps01..ps18/cells.tsv；缺省 /home/user/work/ps）
需 env: guji 在 PATH，GUJI_WORKSPACE=书仓。输出 OUTDIR/pending-sgz.tsv、少见字聚类-sgz.tsv"""
import collections, csv, json, os, subprocess, sys

out = sys.argv[1]
psp = sys.argv[2] if len(sys.argv) > 2 else '/home/user/work/ps'
WANT = ('lib_missing', 'lib_unrecognized', 'lib_sparse_dissent')
os.makedirs(out, exist_ok=True)
rows = []
for v in range(1, 19):
    vv = '%02d' % v
    kinds = {}
    p = f'{psp}{vv}/cells.tsv'
    if os.path.exists(p):
        for r in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'):
            kinds[r['cell']] = r.get('kind', '')
    raw = subprocess.run(['guji', 'pending', 'ls', vv, '--json', '-w', '.'], capture_output=True, text=True).stdout
    try:
        items = json.loads(raw)
    except Exception:
        print(vv, 'ERR'); continue
    for x in items:
        d = x['doc']
        if d.get('pending_reason') not in WANT:
            continue
        cell = x['cell']
        kind = kinds.get(cell, '?')
        top = (d.get('lib_top') or [{}])[0].get('c', '')
        near = any('near' in (a.get('src') or '') for a in (d.get('alt') or [])[:3])
        rows.append([vv, cell, d['pending_reason'], d.get('pending_reason_detail') or '', kind,
                     d.get('refc') or ((d.get('ref') or {}).get('c') if isinstance(d.get('ref'), dict) else d.get('ref')) or '', top, '1' if near else '0', str(x.get('u', ''))])
with open(f'{out}/pending-sgz.tsv', 'w', encoding='utf-8') as f:
    f.write('vol\tcell\treason\tdetail\tkind\tref\ttop\tnear\tu\n')
    for r in rows:
        f.write('\t'.join(r) + '\n')
body = [r for r in rows if r[4] in ('body', '?')]
g = collections.defaultdict(list)
for r in body:
    g[(r[2], r[5])].append(r)
with open(f'{out}/少见字聚类-sgz.tsv', 'w', encoding='utf-8') as f:
    f.write('原因\t整理本字\t格数\t册数\t机器首选\t近形标记\t格号\n')
    for (rs, ch), lst in sorted(g.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        tops = collections.Counter(r[6] for r in lst)
        f.write('\t'.join([rs, ch, str(len(lst)), str(len({r[0] for r in lst})),
                           '/'.join(t for t, _ in tops.most_common(3)),
                           str(sum(r[7] == '1' for r in lst)),
                           ' '.join(f'{r[0]}:{r[1]}' for r in lst)]) + '\n')
print('三类共', len(rows), '格；正文', len(body), '格；组', len(g))
print(collections.Counter(r[2] for r in body), collections.Counter(r[4] for r in rows))
