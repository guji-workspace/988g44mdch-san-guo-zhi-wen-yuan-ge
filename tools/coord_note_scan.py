#!/usr/bin/env python3
"""扫各册 main 包 align_ref 的 coord_note「整页错一列…第 c±1 行」页（拆页偏移 / 页缘半列的检测器）。
用法: coord_note_scan.py <书仓> <册...>  需 env.sh（guji 在 PATH）。逐册 pack fetch 到临时目录、读 align_ref、删。
输出 stdout: 册 页 方向(+1/-1) 列数 note；同时看该页 page_pins 是否已有 row_offset（读 corpus/page_pins.jsonl）。"""
import glob, json, os, re, shutil, subprocess, sys, tempfile
ws, vols = sys.argv[1], sys.argv[2:]
pins = {}
pp = os.environ.get('PINS', '')
if pp and os.path.exists(pp):
    for l in open(pp, encoding='utf-8'):
        if l.strip():
            d = json.loads(l); pins[(str(d['book']).zfill(2), d['page'])] = d.get('row_offset')
def notes(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'coord_note': yield v
            else: yield from notes(v)
    elif isinstance(o, list):
        for v in o: yield from notes(v)
for v in vols:
    d = tempfile.mkdtemp(prefix='cns')
    try:
        subprocess.run(['guji', 'products', 'pack', 'fetch', v, '-w', ws, '--to', d], capture_output=True, text=True)
        for fn in sorted(glob.glob(f'{d}/{v}/align_ref/p*.json')):
            try: j = json.load(open(fn))
            except Exception: continue
            for n in notes(j):
                m = re.search(r'整页错一列：(\d+) 列要对整理本第 c([+-]1) 行', n)
                if m:
                    pg = int(os.path.basename(fn)[1:5])
                    print(v, pg, m.group(2), m.group(1), 'row_offset=%s' % pins.get((v, pg)), flush=True)
    finally:
        shutil.rmtree(d, ignore_errors=True)
