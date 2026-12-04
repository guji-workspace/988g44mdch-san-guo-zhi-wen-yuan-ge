"""三部书通用：殆知阁 jsonl → 逐列整理本 + 页钉位（汉书 make_witness / make_page_pins 的参数化版）。
用法: gen_corpus.py <key> <输出目录(书仓/corpus)>   key ∈ hhs sgz js"""
import sys, json, re, os
sys.path.insert(0, '/home/user/open-guji-cv/scripts')
from dzg_import import column_line
W = '/home/user/work'
CFG = {
 'hhs': dict(files=['0252','0253'], names={'後漢書'}, plan='vols_plan_draft_hhs.json', vols=[1,2,10,25], out='hhs_wyg_daizhige.txt', label='後漢書'),
 'sgz': dict(files=['0254'], names={'三國志','三國志__魏志','三國志__蜀志','三國志__吳志'}, plan='vols_plan_draft_sgz.json', vols=[1,2,11], out='sgz_wyg_daizhige.txt', label='三國志'),
 'js':  dict(files=['0255','0256'], names={'晉書'}, plan='vols_plan_draft_js.json', vols=None, out='js_wyg_daizhige.txt', label='晉書'),
}
key, outdir = sys.argv[1:3]; c = CFG[key]
if len(sys.argv) > 3: c['vols'] = [int(x) for x in sys.argv[3].split(',')]
os.makedirs(outdir + '/daizhige', exist_ok=True)
GLYPH = re.compile(r'[က-႟]')
out = []; n_glyph = 0; n_rec = 0; skipped = {}
rec = {}
for f in c['files']:
    for l in open(f'{W}/dzg/{f}.jsonl', encoding='utf-8'):
        d = json.loads(l)
        if d['book']['name'] not in c['names']:
            skipped[d['book']['name']] = skipped.get(d['book']['name'], 0) + 1; continue
        if d.get('cover') or not d['cols']: continue
        ncol = d['geom'].get('ncol', 8); by = {x['no']: x for x in d['cols']}
        declared = set(d.get('glyphs') or {})
        def one(m):
            global n_glyph
            code = f"U+{ord(m.group()):04X}"
            if code not in declared: raise SystemExit(f"{d['id']} 有缅甸文 {code} 但本叶 glyphs 没登记")
            n_glyph += 1; return '〓'
        n_rec += 1
        rec[(f, d['djvu'], d['page'][-1])] = d['id']
        for h in (0, 1):
            out.append(f"#@ {d['id']} {d['page']} h{h}")
            for k in range(h * ncol, (h + 1) * ncol): out.append(GLYPH.sub(one, column_line(by[k])) if k in by else "")
open(f'{outdir}/{c["out"]}', 'w', encoding='utf-8').write("\n".join(out) + "\n")
print(json.dumps({"records": n_rec, "lines": len(out), "glyph_placeholders": n_glyph, "skipped": skipped}, ensure_ascii=False))
heads = {}
for ln in out:
    if ln.startswith('#@'):
        h = ln[2:].strip(); rid, page, hh = h.split(); heads[(rid, hh)] = h
sp = {f: json.load(open(f'{W}/splits_{f}.json')) for f in c['files']}
plan = json.load(open(f'{W}/{c["plan"]}'))
n_pin = n_all = 0; miss = []
with open(f'{outdir}/page_pins.jsonl', 'w', encoding='utf-8') as fo:
    for p in plan:
        if c['vols'] and p['no'] not in c['vols']: continue
        rows = [r for r in sp[p['vol']] if p['start'] <= r['ia_leaf'] <= p['end']]
        for k, r in enumerate(rows, 1):
            n_all += 1
            part = r['canvas_seq'][-1]
            rid = rec.get((p['vol'], r['ia_leaf'], 'b' if part in 'cd' else 'a'))
            head = heads.get((rid, 'h0' if part in 'ac' else 'h1')) if rid else None
            if head: fo.write(json.dumps({'book': f"{p['no']:02d}", 'page': k, 'head': head}, ensure_ascii=False) + '\n'); n_pin += 1
            else: miss.append((p['no'], k, r['ia_leaf'], part))
print(f'钉 {n_pin}/{n_all} 页；未钉 {len(miss)}：{miss[:12]}')
