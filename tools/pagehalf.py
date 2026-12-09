"""用法: pagehalf.py <册> <页> <上|下> ：页图叠格框（x 为离右缘距离），1 倍裁半页，出 /tmp/rv_<册>_<页>_<半>.png"""
import sys,json
from PIL import Image,ImageDraw
v,p,half=sys.argv[1],int(sys.argv[2]),sys.argv[3]
R='/home/user/988g44mdch-san-guo-zhi-wen-yuan-ge/data_full/'
im=Image.open(f'{R}{v}/{p}.png').convert('RGB');W,H=im.size
d=json.load(open(f'/home/user/work/prod_sgz2/{v}/cell_shrink/p{p:04d}.json'))['char_index']
dr=ImageDraw.Draw(im)
for ci,col in enumerate(d['columns']):
    for ch in col['chars']:
        b=ch.get('bbox_page')
        if not b: continue
        x0,y0,x1,y1=W-b[2],b[1],W-b[0],b[3]
        dr.rectangle([x0,y0,x1,y1],outline=(255,0,0),width=2)
    if col['chars']:
        b=col['chars'][0]['bbox_page'];dr.text((W-b[2]+2,2),f'c{ci+1}',fill=(0,0,255))
y0,y1=(0,H//2+60) if half=='上' else (H//2-60,H)
im.crop((0,y0,W,y1)).save(f'/tmp/rv_{v}_{p}_{"u" if half=="上" else "d"}.png')
print(W,H)
