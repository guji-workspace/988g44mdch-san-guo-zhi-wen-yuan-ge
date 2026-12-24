#!/usr/bin/env python3
"""GUJI-868 副本试做验收（只读）：旧包(★main) vs 试做包，按页单和 CV0 旧格新格对照表核。
用法：sgz868_trial_check.py <册> --old <旧包目录/册> --new <试做包目录/册> --pages 1,14,27,... \
        --map <旧格新格对照 三国志-NN.tsv> [--open-cards <旧卡清单.tsv>] [--excl <排除行.jsonl>] [--out <报告.md>]
包目录要含 char_decide/pNNNN.json（guji products pack fetch <册> --label <标签> --steps char_decide --to <目录>）。
核什么（都是数，退出码＝有无硬伤）：
 A 页单外的页：试做包与旧包逐格 id、字、放行都相同（不同＝硬伤：不该动的页动了）
 B 页单内：新增格数、无对应、整页未切（对照表口径）
 C 人裁（旧包 channel=human）：配上的新格必须仍是同字、仍 channel=human（丢＝硬伤）；挂不上的逐条列出
 D 审→放：旧包未放行（待审）的格，新包对应格若放行＝逐格列（用户令退审的格不得放，这里只出清单，不自动判）
 E 待审卡每张有去向（CV0 12-24 口径）：机器卡＝新格重出／新格已放行／版心残条，否则只列单；用户令类卡必须仍待审，丢或被放行＝硬伤
 F 字变：旧包放行字与新包对应格字不同＝逐格列
 G 排除行：--excl 的行在新包里指向「有字、被放行」的格＝旧 id 撞新正文（硬伤，换页后必须重核）
 H 丢框（CV0 12-24 加）：页单内逐格比，旧包有字的格、或书文有字的格（--booktext <NN.char.json> 配 --uid <uid/NN.jsonl>，按 u 对上旧格），新包没有对应框＝一格都不能有（硬伤）；
   另按列报旧／新有字格数，新少于旧的列逐列列出
"""
import json,glob,csv,re,sys,os,argparse,collections
ap=argparse.ArgumentParser(); ap.add_argument('vol'); ap.add_argument('--old',required=True); ap.add_argument('--new',required=True)
ap.add_argument('--pages',required=True); ap.add_argument('--map'); ap.add_argument('--open-cards'); ap.add_argument('--excl'); ap.add_argument('--out'); ap.add_argument('--booktext'); ap.add_argument('--uid'); ap.add_argument('--decisions')
a=ap.parse_args(); vol=a.vol.zfill(2)
pages={int(x) for x in a.pages.split(',') if x}
def load(d):
    cells={}
    for f in sorted(glob.glob(os.path.join(d,'char_decide','p*.json'))):
        cd=json.load(open(f,encoding='utf-8'))['char_decide']
        for c in cd['columns']:
            for x in c.get('chars',[]):
                ev=x.get('evidence') or {}
                cells[x['id']]=dict(page=cd['page'],col=c['col'],char=x.get('char'),admit=bool(x.get('admit')),ch=x.get('channel'),excl=bool(isinstance(ev,dict) and ev.get('excluded')))
    return cells
O=load(a.old); N=load(a.new)
pg=lambda i:int(i.split(':')[1])
rep=[]; bad=0
def hard(msg): 
    global bad; bad+=1; rep.append('**硬伤** '+msg)
# A
outO={i for i in O if pg(i) not in pages}; outN={i for i in N if pg(i) not in pages}
dA=[i for i in outO|outN if (i in O)!=(i in N) or (i in O and (O[i]['char'],O[i]['admit'])!=(N[i]['char'],N[i]['admit']))]
rep.append(f'A 页单外的页：旧 {len(outO)} 格／新 {len(outN)} 格，id／字／放行不同 {len(dA)} 格（页 {sorted({pg(i) for i in dA})[:20]}）')
if dA: hard('A 页单外的页有变动')
# mapping
M={}; status=collections.Counter()
if a.map:
    rows=list(csv.reader(open(a.map,encoding='utf-8'),delimiter='\t'))[1:]
    for r in rows:
        status[r[0]]+=1
        if r[0]=='配上' and r[4]: M[r[1]]=r[4]
    rep.append('B 对照表状态：'+'、'.join(f'{k} {v}' for k,v in status.items()))
newcnt=sum(1 for i in N if pg(i) in pages); oldcnt=sum(1 for i in O if pg(i) in pages)
rep.append(f'B 页单内格数：旧 {oldcnt}／新 {newcnt}（差 {newcnt-oldcnt:+d}）')
def newof(i): return M.get(i, i if i in N and not a.map else None)
# C
hum=[i for i,x in O.items() if x['ch']=='human' and pg(i) in pages]
lost=[];changed=[]
for i in hum:
    j=newof(i)
    if j is None or j not in N: lost.append(i)
    elif N[j]['char']!=O[i]['char'] or N[j]['ch']!='human': changed.append((i,j,O[i]['char'],N[j]['char'],N[j]['ch']))
if a.decisions and a.uid:
    _k2u={}
    for l in open(a.uid,encoding='utf-8'):
        _r=json.loads(l)
        for k,u in (_r.get('map') or {}).items(): _k2u[k]=u
    _hu={json.loads(l)['u'] for l in open(a.decisions,encoding='utf-8') if json.loads(l)['level']!='ai'}
    _real=[i for i in hum if _k2u.get(i) in _hu]
    rep.append(f'C 注：旧包 channel=human 含 AI 事件放行；其中 level=human 的真人裁 {len(_real)} 格、AI 事件 {len(hum)-len(_real)} 格（按 u 查 --decisions）')
rep.append(f'C 人裁（旧包 human 格，页单内）{len(hum)} 格：新包同字仍 human {len(hum)-len(lost)-len(changed)}，挂不上 {len(lost)}，字变／不再 human {len(changed)}')
for i in lost: rep.append(f'  - 人裁挂不上 {i} 「{O[i]["char"]}」')
for t in changed: rep.append(f'  - 人裁变了 {t}')
if lost or changed: hard('C 人裁丢失或变了（挂不上的要列单给用户，不静默）')
# D/F
dd=[];ff=[]
for i,x in O.items():
    if pg(i) not in pages: continue
    j=newof(i)
    if j is None or j not in N: continue
    if (not x['admit']) and N[j]['admit']: dd.append((i,j,x['char'],N[j]['char']))
    if x['admit'] and N[j]['admit'] and x['char']!=N[j]['char']: ff.append((i,j,x['char'],N[j]['char']))
rep.append(f'D 审→放（旧未放行、新放行）{len(dd)} 格；F 放行字变 {len(ff)} 格')
for t in dd[:60]: rep.append(f'  - 审→放 {t}')
for t in ff[:60]: rep.append(f'  - 字变 {t}')
# E 待审卡「每张旧卡有去向」（CV0 12-24 口径，取代 1:1 迁移）：
#   机器卡：去向 ＝ 新格重出（旧格对应到新格、新格未放行）／新格已放行（映射到了、新包放行）／版心残条（旧格无对应、落在 --excl 排除行或新包 excluded）；
#           其余「无去向」只列单，不算硬伤，换页后由本线按页重出。
#   用户令类（卡类非机器卡，或带用户令标记：本线手挂／GM3／用户令退审）：必须仍待审＝新格存在且新包未放行，或已手挂到新格；挂不上、或新包放行 ＝ 硬伤。
if a.open_cards:
    cards=list(csv.DictReader(open(a.open_cards,encoding='utf-8'),delimiter='\t'))
    opn=[r for r in cards if r.get('状态')=='open']
    exset=set()
    if a.excl:
        for l in open(a.excl,encoding='utf-8'): exset.add(json.loads(l)['instance_id'])
    dest=collections.Counter(); nodest=[]; user_bad=[]; user_ok=0
    for r in opn:
        i=r['格id']; j=newof(i); isuser=(r.get('卡类','')!='机器卡(管线)') or bool(r.get('用户令标记'))
        has=j is not None and j in N
        if isuser:
            if not has: user_bad.append((i,'无对应新格（必须逐张手挂新格并仍待审）',r.get('卡类'),r.get('用户令标记')))
            elif N[j]['admit'] and not N[j]['excl'] and O.get(i,{}).get('admit') is False: user_bad.append((i,'旧未放行→新格放行 '+j,r.get('卡类'),r.get('用户令标记')))  # 包里 admit 是未叠卡的状态，旧已放行的靠卡压住，卡要随格迁到新格
            else: user_ok+=1
            continue
        if has:
            if N[j]['excl']: dest['版心残条／已排除']+=1
            elif N[j]['admit']: dest['新格已放行']+=1
            else: dest['新格重出（仍待审）']+=1
        elif i in exset: dest['版心残条（排除行）']+=1
        else: nodest.append(i); dest['无去向（待按页重出）']+=1
    nu=sum(1 for r in opn if (r.get('卡类','')!='机器卡(管线)') or r.get('用户令标记'))
    rep.append(f'E 旧开卡 {len(opn)} 张：机器卡 {len(opn)-nu} 张去向 '+'、'.join(f'{k} {v}' for k,v in dest.items())+f'；用户令类 {nu} 张，仍待审 {user_ok}，出问题 {len(user_bad)}')
    for t in user_bad: rep.append(f'  - 用户令类卡出问题 {t}')
    for i in nodest[:40]: rep.append(f'  - 机器卡无去向 {i}（换页后按页重出，逐张带原因／候选／备注）')
    if user_bad: hard('E 用户令类待审卡丢失或被放行')
# G
if a.excl:
    g=[]
    for l in open(a.excl,encoding='utf-8'):
        r=json.loads(l); i=r['instance_id']
        if i in N and pg(i) in pages and N[i]['admit'] and not N[i]['excl']: g.append(i)
    rep.append(f'G 排除行指向新包里「有字且放行」的格：{len(g)} 个（旧 id 撞新正文，硬伤）')
    for i in g[:40]: rep.append(f'  - {i} 「{N[i]["char"]}」')
    if g: hard('G 排除行撞到新正文')
# H 丢框：旧包有字／书文有字的格，新包必须有对应框
hold=[i for i,x in O.items() if pg(i) in pages and x['char'] not in (None,'','□') and not x['excl']]
miss=[i for i in hold if (lambda j: j is None or j not in N)(newof(i))]
rep.append(f'H 丢框：页单内旧包有字格 {len(hold)}，新包没有对应框 {len(miss)}')
for i in miss[:40]: rep.append(f'  - 旧包有字、新包无框 {i} 「{O[i]["char"]}」')
if miss: hard('H 旧包有字的格新包没有框')
if a.booktext and a.uid:
    k2u={}
    for l in open(a.uid,encoding='utf-8'):
        r=json.loads(l)
        for k,u in (r.get('map') or {}).items(): k2u[k]=u
    u2k={}
    for k,u in k2u.items(): u2k.setdefault(u,k)
    bt=[]
    def w(o):
        if isinstance(o,dict):
            if 'a' in o and 'c' in o and 'u' in o: bt.append(o)
            else:
                for x in o.values(): w(x)
        elif isinstance(o,list):
            for x in o: w(x)
    w(json.load(open(a.booktext,encoding='utf-8')))
    bmiss=[];bn=0
    for c in bt:
        if c['c']=='□' or c.get('lacuna'): continue
        k=u2k.get(c['u'])
        if k is None or pg(k) not in pages: continue
        bn+=1
        j=newof(k)
        if j is None or j not in N: bmiss.append((c['a'],c['c'],k+('（旧包也无框）' if k not in O else '')))
    rep.append(f'H 丢框（书文）：页单内书文有字格 {bn}，新包没有对应框 {len(bmiss)}')
    for t in bmiss[:40]: rep.append(f'  - 书文有字、新包无框 书文{t[0]}「{t[1]}」旧包{t[2]}')
    if bmiss: hard('H 书文有字的格新包没有框')
colO=collections.Counter((pg(i),x['col']) for i,x in O.items() if pg(i) in pages and x['char'] not in (None,'','□') and not x['excl'])
colN=collections.Counter((pg(i),x['col']) for i,x in N.items() if pg(i) in pages and x['char'] not in (None,'','□') and not x['excl'])
less=[(k,colO[k],colN.get(k,0)) for k in sorted(colO) if colN.get(k,0)<colO[k]]
rep.append(f'H 按列：旧有字格数大于新的列 {len(less)} 个（列号随换页可能移位，仅供参考）')
for k,o,n in less[:30]: rep.append(f'  - 页{k[0]}列{k[1]}：旧 {o}／新 {n}')
rep.append(f'\n结论：硬伤 {bad} 项')
txt='\n'.join(rep); print(txt)
if a.out: open(a.out,'w',encoding='utf-8').write(txt+'\n')
sys.exit(1 if bad else 0)
