#!/usr/bin/env python3
"""只读检测：边缘页「最外一列是邻叶窄条（管线已按版心拒掉）、真版心落在它里面一列」的候选。
用法：rightedge_banxin_scan.py <char_decide 目录> <册> [--loose]
  先 `guji products pack fetch <册> --label <★main 标签> --steps char_decide --to <目录>`（约 40M／册，扫完删）。
输出 TSV：册 页 侧(R=第1列在右 / L=最大列号在左) 内侧列ok 格数 放行格数 前14字
判据（只用 char_decide，不看图判字）：
  ① 最外列 ok=False 且 error 含「non_body_column」「版心」（贴边窄条被判成书口）；
  ② 内侧列 ok=True，但格数 ≤14 且放行格 ≤1（版心被当正文切成十来格乱字，几乎没有放行）。
  --loose 去掉②，列出所有「最外列被拒为版心」的页，便于看内侧列是不是真正文。
命中只是候选：必须叠框图看过（叠框一律 W−x，不让 AI 读字）才算确认；人裁数另查 feedback/decisions。
三国志 12-24 实测：18 册 strict 只命中 13:174（内侧列 10 格乱字，0 人裁／0 用户票）；loose 另有 7 页内侧列是满格真正文，不是版心。"""
import json,sys,glob,os
args=[a for a in sys.argv[1:] if not a.startswith('--')]; loose='--loose' in sys.argv
d,vol=args[0],args[1]
for f in sorted(glob.glob(os.path.join(d,'p*.json'))):
    try: cd=json.load(open(f,encoding='utf-8'))['char_decide']
    except Exception: continue
    cols={c['col']:c for c in cd.get('columns',[])}
    if len(cols)<3: continue
    mx=max(cols)
    for side,a,b in (('R',1,2),('L',mx,mx-1)):
        c1,c2=cols.get(a),cols.get(b)
        if not c1 or not c2 or c1.get('ok') is not False: continue
        e=c1.get('error','')
        if 'non_body_column' not in e or '版心' not in e: continue
        ch=c2.get('chars',[]); adm=sum(1 for x in ch if x.get('admit'))
        if loose or (c2.get('ok') is True and len(ch)<=14 and adm<=1):
            print(vol,cd['page'],side,'c2ok=%s'%c2.get('ok'),len(ch),adm,''.join(x.get('char') or '□' for x in ch)[:14],sep='\t')
