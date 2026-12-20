#!/usr/bin/env python3
"""汉书02线：列首/列尾被截字单列钉修草稿。用法 tail_pin.py <tsv(册 页 列 which slot h e r)> <outdir> [--write]
对每行：seg pin 出草稿，取草稿中最上(first)/最下(last)的非夹注格，把 y0 向上/y1 向下延 e+3（列内坐标=草稿坐标），重出草稿（--write 则写入）。夹注格/找不到的跳过并报。"""
import sys,json,subprocess,os
tsv,out=sys.argv[1],sys.argv[2]; write='--write' in sys.argv
W='/home/user/988g89tszv-han-shu-wen-yuan-ge'; os.chdir(W)
G=['/root/bin/gj','guji','seg','pin']
for l in open(tsv).read().split('\n'):
    if not l: continue
    v,p,c,w,s,h,e,r=l.split('\t'); sp=f'{v}:{p}:{c}'; d=f'{out}/{v}-{p}-{c}'
    os.makedirs(d,exist_ok=True)
    subprocess.run(G+[sp,'-w','.','--out',d],capture_output=True)
    try: it=json.load(open(f'{d}/item.json'))
    except Exception as ex: print(sp,'草稿失败'); continue
    cs=it['expected']['cells']
    if w=='last': t=max(cs,key=lambda x:x['y1']); 
    else: t=min(cs,key=lambda x:x['y0'])
    if t.get('sub') or t['kind'] not in('char',):
        print(sp,w,'目标是夹注/非char格，跳过',t.get('sub'),t['kind']); continue
    e=int(e)
    if w=='last': arg=f"{t['slot']}.y1={int(t['y1'])+e+3}"
    else: arg=f"{t['slot']}.y0={int(t['y0'])-e-3}"
    cmd=G+[sp,'-w','.','--move',arg,'--out',d]
    if write: cmd+=['--write','--why',f'列{ "尾" if w=="last" else "首"}格被截字（框外连续墨 {e}px）延框，汉书02线 12-20']
    q=subprocess.run(cmd,capture_output=True,text=True)
    print(sp,w,arg,'OK' if q.returncode==0 else 'ERR '+q.stdout[-200:]+q.stderr[-200:])
