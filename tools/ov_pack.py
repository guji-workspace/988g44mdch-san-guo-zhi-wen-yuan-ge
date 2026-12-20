#!/usr/bin/env python3
"""ov_pack.py <pack根/<册>目录> <册> <页> <输出png>：cell_shrink 全格叠框（W−x），半尺寸。"""
import json,sys
from PIL import Image,ImageDraw
root,v,p,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
d=json.load(open(f'{root}/cell_shrink/p{p:04d}.json'))['char_index']
im=Image.open(f'/home/user/988g44mdch-san-guo-zhi-wen-yuan-ge/data_full/{v}/{p}.png').convert('RGB');W,H=im.size;dr=ImageDraw.Draw(im)
for col in d['columns']:
    for c in col['chars']:
        b=c['bbox_page'];dr.rectangle([W-b[2],b[1],W-b[0],b[3]],outline=(0,170,0),width=3)
im.resize((W//2,H//2)).save(out)
