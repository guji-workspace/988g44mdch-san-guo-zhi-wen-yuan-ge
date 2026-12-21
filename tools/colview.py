#!/usr/bin/env python3
"""整列看图：colview.py out.png 册:页:列 … ；红框=row_segment 各格，蓝字=槽号；按 0.4 缩放，列宽取格范围±10。"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',16)
S=0.4; tiles=[]
for sp in sys.argv[2:]:
    v,p,c=sp.split(':'); p=int(p); c=int(c)
    d=json.load(open(f'/home/user/work/prod_new/{v}/row_segment/p{p:04d}.json'))['cells']
    im=Image.open(f'data_full/{v}/{p}.png').convert('RGB'); W=im.size[0]
    cs=[x for x in d['columns'] if x['col']==c][0]['cells']
    xs=[W-q[0] for x in cs for q in x['quad_page']]; ys=[q[1] for x in cs for q in x['quad_page']]
    x0,x1=int(min(xs))-10,int(max(xs))+10; y0=max(0,int(min(ys))-60); y1=min(im.size[1],int(max(ys))+60)
    t=im.crop((x0,y0,x1,y1)); dr=ImageDraw.Draw(t)
    for x in cs:
        pts=[(W-q[0]-x0,q[1]-y0) for q in x['quad_page']]
        dr.polygon(pts,outline=(220,0,0),width=2); dr.text((pts[0][0]+3,pts[0][1]+2),str(x['slot'])+(x['sub'] or ''),fill=(0,0,255),font=F)
    t=t.resize((int(t.width*S),int(t.height*S)))
    tl=Image.new('RGB',(max(t.width,110),t.height+18),'white'); tl.paste(t,(0,18)); ImageDraw.Draw(tl).text((1,0),f'{sp} n{len(cs)}',fill=(0,0,0),font=F); tiles.append(tl)
H=max(t.height for t in tiles); M=Image.new('RGB',(sum(t.width+6 for t in tiles),H),'white'); x=0
for t in tiles: M.paste(t,(x,0)); x+=t.width+6
M.save(sys.argv[1]); print(M.size)
