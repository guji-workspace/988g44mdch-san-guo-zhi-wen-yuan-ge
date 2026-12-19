#!/usr/bin/env python3
"""切分疑似统一判据（三书共用）：cut-gate（cellq_scan，min≥0.3）分数 × 线上待审原因。
用法: seg_suspect.py <册…>  需 env: guji 在 PATH，GUJI_WORKSPACE=书仓，cellq 结果在 $CQ_DIR/<册>.tsv（缺省 /home/user/work/cq_low）
分类（每格一行输出到 $OUT 缺省 /home/user/work/seg_suspect.tsv）：
  P-SEG     待审且原因是 seg_*（已知切分类）
  P-MISS    待审但原因不是 seg_*、cq≥0.5   ← 旧口径漏掉的切分疑似（不上字形快审页、不当少见字/形近字格）
  R-HI      已放行、cq≥0.8（≥0.95 另标 R-HI95）  ← 放行格的切分复核对象（抽看：≥0.95 约一成真错）
  R-MID     已放行、0.5≤cq<0.8（抽看 20 格基本都对，不单独复核）
阶段 A 的「真切分缺陷率」口径改为：(P-SEG + P-MISS + 放行里看图确认的错) ÷ 全书格数，并同时报「待审池中切分类占比」。"""
import csv, json, os, subprocess, sys
cq = os.environ.get('CQ_DIR', '/home/user/work/cq_low'); out = os.environ.get('OUT', '/home/user/work/seg_suspect.tsv')
fo = open(out, 'w'); fo.write('vol\tcell\tclass\tcq\ttype\treason\n'); cnt = {}
for vv in sys.argv[1:]:
    items = json.loads(subprocess.run(['guji', 'pending', 'ls', vv, '--json', '-w', '.'], capture_output=True, text=True).stdout)
    pend = {x['cell']: (x['doc'].get('pending_reason') or '') for x in items}
    for r in csv.DictReader(open(f'{cq}/{vv}.tsv'), delimiter='\t'):
        cid = '%s:%s:%s%s' % (r['page'], r['col'], r['slot'], r['sub'] or ''); m = float(r['max'])
        t = max(('foreign', 'trunc', 'merge', 'split'), key=lambda a: float(r[a]))
        if cid in pend:
            c = 'P-SEG' if pend[cid].startswith('seg_') else ('P-MISS' if m >= .5 else None)
        else:
            c = 'R-HI95' if m >= .95 else 'R-HI' if m >= .8 else 'R-MID' if m >= .5 else None
        if c:
            fo.write(f'{vv}\t{cid}\t{c}\t{m:.3f}\t{t}\t{pend.get(cid, "")}\n'); cnt[(vv, c)] = cnt.get((vv, c), 0) + 1
fo.close()
for vv in sys.argv[1:]: print(vv, {c: cnt.get((vv, c), 0) for c in ('P-SEG', 'P-MISS', 'R-HI95', 'R-HI', 'R-MID')})
