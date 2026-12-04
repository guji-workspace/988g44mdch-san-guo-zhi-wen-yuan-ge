"""写工作区骨架：config/book_defaults.yaml、books/<册>.yaml、corpus/。用法 mk_ws.py <key> <工作区目录>"""
import sys, json, shutil, os
from pathlib import Path
key, ws = sys.argv[1], Path(sys.argv[2])
W = Path('/home/user/work')
C = {
 'hhs': dict(bid='988g25ri0x', title='後漢書', full='後漢書（欽定四庫全書文淵閣本）', short='hhs', plan='vols_plan_draft_hhs.json', wit='hhs_wyg_daizhige.txt', files='0252–0253（不含補後漢書年表、兩漢刊誤補遺）', anchor='後漢書', nvols=32),
 'sgz': dict(bid='988g44mdch', title='三國志', full='三國志（欽定四庫全書文淵閣本）', short='sgz', plan='vols_plan_draft_sgz.json', wit='sgz_wyg_daizhige.txt', files='0254（不含三國史辨誤、三國志補注、諸史然疑）', anchor='三國志', nvols=18),
 'js':  dict(bid='988g02jb4n', title='晉書', full='晉書（欽定四庫全書文淵閣本）', short='js', plan='vols_plan_draft_js.json', wit='js_wyg_daizhige.txt', files='0255–0256（不含晉書音義）', anchor='晉書', nvols=39),
}[key]
vols = [int(x) for x in sys.argv[3].split(',')]
plan = {p['no']: p for p in json.load(open(W / C['plan']))}
(ws / 'config').mkdir(exist_ok=True); (ws / 'books').mkdir(exist_ok=True); (ws / 'corpus').mkdir(exist_ok=True)
(ws / 'config/book_defaults.yaml').write_text(f"""# {C['full']}：全部册共用。半叶八行、每行 21 字（殆知阁 geom：cap 21、ncol 8），大字正文夹双行小注。版式同史記、汉书。
book_id: {C['bid']}
book_title: {C['full']}
volume_width: 2          # 预计 {C['nvols']} 册 → 2 位
edition: keben
expected_cols: 8
chars_per_line: 21
ink: {{}}                   # 新书缺省二值（用户 11-17 定）
src_w: 1600               # 国内书影宽（文渊阁整套 1600，用户 11-26 定）
cos_iou_min: 0.87         # 同汉书：小注密，1600 宽 IoU 偏低但摆位分 ≥0.98
groups: {{config: wenyuange@7, glyph: [wyg]}}   # 文渊阁组共用配置
# 上下外框一定存在；探不到按册 outer_gap 估（只给 border_detect 判框型）
frame_declared: {{top: 2, bottom: 2}}
references:
  - file: {C['wit']}
    quality: best
    label: 殆知阁文渊阁光盘版（{C['files']}）
    line_is_column: true
    form: column
params:
  align_ref:
    # 逐页钉位：我们的页 ↔ 殆知阁半叶（tools/gen_corpus.py 生成，WYG 12-04）
    page_pins: page_pins.jsonl
  row_segment:
    layout_prior: corpus/daizhige/layout_slots.jsonl
    roster_title_anchor: {C['anchor']}
    roster_ref_corpus: daizhige
    roster_ref_pins: page_pins.jsonl
""", encoding='utf-8')
for v in vols:
    p = plan[v]; n = (p['end'] - p['start'] + 1) * 4
    dev = [max(1, int(n * f)) for f in (0.1, 0.3, 0.5, 0.7, 0.85, 0.95)]
    (ws / f'books/{v:02d}.yaml').write_text(f"""# {C['title']}文淵閣本第 {v} 册（{p['rolls'][0]}…{p['rolls'][-1]}）：Commons 文淵閣四庫全書 {p['vol']}冊.djvu 第 {p['start']}–{p['end']} 页，一页拆四个半叶（上下两开）。
id: "{v:02d}"
title: {C['title']} 第{v}册
raw_dir: data_full/{v:02d}
raw_pattern: "{{page}}.png"
cv_version: "0.10.31"
dev_set: {dev}
notes: "开书体检试跑册（WYG 12-04）；页数以登记页表为准。"
params:
  row_segment:
    layout_prior: corpus/daizhige/layout_slots.jsonl
""", encoding='utf-8')
cd = Path(f'/home/user/work/corp_{key}')
shutil.copy(cd / C['wit'], ws / 'corpus' / C['wit']); shutil.copy(cd / 'page_pins.jsonl', ws / 'corpus/page_pins.jsonl')
shutil.copytree(cd / 'daizhige', ws / 'corpus/daizhige', dirs_exist_ok=True)
print('ok', key, vols)
