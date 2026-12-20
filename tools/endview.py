#!/usr/bin/env python3
"""汉书02线：列首/列尾叠框看图。用法（在书仓根目录跑）endview.py <out.png> <册:页:列:first|last> …  取框外各 260px 到框内 420px。"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',22)
tiles=[]
for sp in sys.argv[2:]:
    v,p,c,w=sp.split(':'); p=int(p); c=int(c)
    d=json.load(open(f'/home/user/work/prod_new/{v}/row_segment/p{p:04d}.json'))['cells']
    im=Image.open(f'data_full/{v}/{p}.png').convert('RGB'); W=im.size[0]
    cs=[x for x in d['columns'] if x['col']==c][0]['cells']
    xs=[W-q[0] for x in cs for q in x['quad_page']]
    x0,x1=int(min(xs))-10,int(max(xs))+10
    if w=='first':
        y0=min(q[1] for x in cs for q in x['quad_page']); ya=max(0,int(y0)-260); yb=int(y0)+420
    else:
        y1=max(q[1] for x in cs for q in x['quad_page']); ya=max(0,int(y1)-420); yb=min(im.size[1],int(y1)+260)
    t=im.crop((x0,ya,x1,yb)); dr=ImageDraw.Draw(t)
    for x in cs:
        pts=[(W-q[0]-x0,q[1]-ya) for q in x['quad_page']]
        dr.polygon(pts,outline=(220,0,0),width=2); dr.text((pts[0][0]+3,pts[0][1]+2),str(x['slot'])+(x['sub'] or ''),fill=(0,0,255),font=F)
    tl=Image.new('RGB',(t.width,t.height+24),'white'); tl.paste(t,(0,24)); ImageDraw.Draw(tl).text((2,1),sp,fill=(0,0,0),font=F); tiles.append(tl)
H=max(t.height for t in tiles); M=Image.new('RGB',(sum(t.width+6 for t in tiles),H),'white'); x=0
for t in tiles: M.paste(t,(x,0)); x+=t.width+6
M.save(sys.argv[1]); print(M.size)
