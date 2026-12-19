#!/usr/bin/env python3
"""批D 剔页：从 page_switches 的 cell_shrink/no_table_raise_guard 批D行里撤页。用法: bd_exclude.py 册:页 [册:页…]
先 db pull --force --only corpus/page_switches.jsonl；改完 db push --only corpus/page_switches.jsonl"""
import json, sys
f = '/home/user/work/dh2/main/988g44mdch/corpus/page_switches.jsonl'
ex = {}
for s in sys.argv[1:]:
    v, p = s.split(':'); ex.setdefault(v, set()).add(int(p))
rows = []; n = 0
for l in open(f, encoding='utf-8'):
    if not l.strip(): continue
    d = json.loads(l)
    st = d.get('set', {})
    if d['book'] in ex and ('patch_line_erase' in st or 'no_table_raise_guard' in st):
        ps = [p for p in d['pages'] if p not in ex[d['book']]]
        n += len(d['pages']) - len(ps); d['pages'] = ps
        if not ps: continue
    rows.append(json.dumps(d, ensure_ascii=False) + "\n")
open(f, 'w', encoding='utf-8').writelines(rows)
print('撤页', n)
