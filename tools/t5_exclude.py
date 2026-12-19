#!/usr/bin/env python3
"""T5 剔页：把页从 edge_half_first 页开关行里撤掉，并恢复这些页的 row_offset=+1（库里与已落册的 row_offset 重放一致）。
用法: t5_exclude.py 册:页 [册:页…]   先 db sync、db pull --force --only corpus/page_pins.jsonl corpus/page_switches.jsonl；改完 db push --only 两个文件"""
import json, sys
D = '/home/user/work/dh2/main/988g44mdch/corpus'
ex = {}
for s in sys.argv[1:]:
    v, p = s.split(':'); ex.setdefault(v, set()).add(int(p))
f = D + '/page_pins.jsonl'; out = []; n = 0
for l in open(f, encoding='utf-8'):
    if not l.strip(): continue
    d = json.loads(l)
    if d.get('book') in ex and d.get('page') in ex[d['book']] and 'row_offset' not in d:
        d['row_offset'] = 1; n += 1
    out.append(json.dumps(d, ensure_ascii=False) + "\n")
open(f, 'w', encoding='utf-8').writelines(out)
f = D + '/page_switches.jsonl'; rows = []
for l in open(f, encoding='utf-8'):
    if not l.strip(): continue
    d = json.loads(l)
    if d.get('step') == 'border_detect' and d.get('set', {}).get('edge_half_first') and d['book'] in ex:
        d['pages'] = [p for p in d['pages'] if p not in ex[d['book']]]
        if not d['pages']: continue
    rows.append(json.dumps(d, ensure_ascii=False) + "\n")
open(f, 'w', encoding='utf-8').writelines(rows)
print('row_offset 恢复', n, '页')
