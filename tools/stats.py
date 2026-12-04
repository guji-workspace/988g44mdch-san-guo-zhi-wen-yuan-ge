import json, sys, glob, collections, os
prod, vol = sys.argv[1:3]
d = f'{prod}/{vol}'
def pg(f): return int(os.path.basename(f)[1:-5])
adm = collections.Counter(); ptype = collections.Counter(); ncols = collections.Counter(); rej = []; flags = collections.Counter()
for f in glob.glob(f'{d}/border_detect_gate/p*.json'):
    m = json.load(open(f))['border_detect_gate_manifest']
    adm[m['admitted']] += 1; ptype[m.get('page_type')] += 1; ncols[m.get('n_cols')] += 1
    if not m['admitted']: rej.append((pg(f), m.get('page_type'), m.get('n_cols'), (m.get('reject') or [''])[0][:30]))
    for fl in m.get('flags') or []: flags[fl.split('：')[0]] += 1
tot = sum(adm.values())
print(f'册{vol} 页闸：{tot} 页，放行 {adm[True]}（{100*adm[True]/max(tot,1):.1f}%），页型 {dict(ptype)}，列数 {dict(sorted(ncols.items(), key=str))}')
print('  旗：', dict(flags.most_common(5))); print('  拒：', sorted(rej)[:20])
cg = glob.glob(f'{d}/cut_gate/p*.json')
if cg:
    cols = adm_c = 0; cf = collections.Counter(); badp = []
    for f in cg:
        m = json.load(open(f))['gate_manifest']
        n = len(m.get('columns', [])); a = sum(1 for c in m.get('columns', []) if c.get('admitted')); cols += n; adm_c += a
        for c in m.get('columns', []):
            for fl in c.get('flags') or []: cf[(fl if isinstance(fl, str) else str(fl)).split('：')[0][:24]] += 1
        if a < n: badp.append((pg(f), n - a))
    print(f'  cut_gate：{len(cg)} 页 {cols} 列，列闸放行 {adm_c}（{100*adm_c/max(cols,1):.1f}%）；列旗 {dict(cf.most_common(6))}；有拦页 {sorted(badp)[:10]}')
