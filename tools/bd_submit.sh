#!/bin/bash
export GUJI_AUTO_ONLINE_LISTS=0   # manager>=0.8.125 标 main 会对有待审文件的册自动落册，必须关（GM2 12-24）
# 用法: bd_submit.sh <册>   批D页开关(cell_shrink patch_line_erase + row_segment no_table_raise_guard)并入中心库 → 页级重放
# 先 db sync；读 reports/批D检测/page_switches-sgz<册>.jsonl；roster_title_dp 不在此（需叠框对比）
cd /home/user/988g44mdch-san-guo-zhi-wen-yuan-ge
source /home/user/work/env.sh; export GUJI_MANAGER_VERSION=0.8.29
V=$1
D=/home/user/work/dh2/main/988g44mdch/corpus
guji db pull --force --only corpus/page_switches.jsonl >/dev/null 2>&1
python3 - "$V" <<'P'
import json,sys
V=sys.argv[1]; D='/home/user/work/dh2/main/988g44mdch/corpus/page_switches.jsonl'
def ex(ps):
    o=[]
    for p in ps:
        if isinstance(p,str) and '-' in p: a,b=p.split('-'); o+=range(int(a),int(b)+1)
        else: o.append(int(p))
    return sorted(set(o))
rows=[json.loads(l) for l in open(D,encoding='utf-8') if l.strip()]
have={(r['book'],r['step'],json.dumps(r['set'],sort_keys=True)) for r in rows}
new=[];pg=set();froms=[]
for l in open(f'reports/批D检测/page_switches-sgz{V}.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if r['set'].get('roster_title_dp'): continue
    r['pages']=ex(r['pages'])
    if not r['pages']: continue
    k=(r['book'],r['step'],json.dumps(r['set'],sort_keys=True))
    if k in have: print('已有',k); continue
    new.append(r); pg|=set(r['pages']); froms.append(r['step'])
if not new: print('NONE'); sys.exit(0)
with open(D,'a',encoding='utf-8') as f:
    for r in new: f.write(json.dumps(r,ensure_ascii=False)+"\n")
open(f'/tmp/bd_pages_{V}.txt','w').write(','.join(map(str,sorted(pg))))
open(f'/tmp/bd_from_{V}.txt','w').write('row_segment' if 'row_segment' in froms else 'cell_shrink')
print('并入',len(new),'行，页',len(pg))
P
[ -f /tmp/bd_pages_$V.txt ] || exit 0
guji db push -w . --only corpus/page_switches.jsonl 2>&1 | tail -1
PG=$(cat /tmp/bd_pages_$V.txt); FR=$(cat /tmp/bd_from_$V.txt)
OUT=$(guji job submit --kind rerun --book $V --book-id 988g44mdch --corpus 6 --cv e225b0bad1e6e610056ab90b8f38c04fe28150e5 --manager-min 0.8.24 --from $FR --pages $PG --base main --no-base-check --why "三国志$V 批D页级开关重放（patch_line_erase/no_table_raise_guard；WYG自修）" 2>&1)
J=$(echo "$OUT" | grep -o "已排队 #[0-9]*" | grep -o "[0-9]*")
echo "$V from=$FR job=$J"; echo "$OUT" | tail -2
[ -n "$J" ] && printf "$V\t批D页开关重放(from $FR)\t$J\t$(date -u +%FT%TZ)\n" >> 经验/批量单号.tsv
rm -f /tmp/bd_pages_$V.txt /tmp/bd_from_$V.txt
