#!/usr/bin/env python3
"""扫描拼缝双横线页：整页通栏的细横线（≤7 行、墨占中段宽 >50%）离上/下粗框带 >40px，横穿首/末行字。
用法: seam_scan.py <册…>   读 data_full/<册>/<页>.png，输出 /home/user/work/seam_out/<册>.tsv（册 页 边 缝y 建议hint）"""
import sys, os, glob, numpy as np
from PIL import Image
def runs(mask):
    out=[]; s=None
    for i,m in enumerate(mask):
        if m and s is None: s=i
        if not m and s is not None: out.append((s,i-1)); s=None
    if s is not None: out.append((s,len(mask)-1))
    return out
os.makedirs('/home/user/work/seam_out',exist_ok=True)
for v in sys.argv[1:]:
    rows=[]
    for f in sorted(glob.glob(f'data_full/{v}/*.png'), key=lambda x:int(os.path.basename(x)[:-4])):
        p=int(os.path.basename(f)[:-4])
        im=np.array(Image.open(f).convert('L')); h,w=im.shape
        b=im<128; x0,x1=int(w*0.1),int(w*0.9)
        prof=b[:,x0:x1].mean(axis=1)
        top=runs(prof[:450]>0.5); bot=runs(prof[h-450:]>0.5); bot=[(a+h-450,e+h-450) for a,e in bot]
        # top: first thick band
        thick=[r for r in top if r[1]-r[0]>=7]
        if thick:
            be=thick[0][1]
            thin=[r for r in top if r[0]>be+40 and r[1]-r[0]<=7]
            if thin:
                a=be+8; e=thin[0][0]-4
                dens=float(prof[a:e].mean()) if e>a else 0.0
                rows.append((v,p,'top',thin[0][0],be+2,round(dens,3)))
        thickb=[r for r in bot if r[1]-r[0]>=7]
        if thickb:
            bs=thickb[-1][0]
            thin=[r for r in bot if r[1]<bs-40 and r[1]-r[0]<=7]
            near=[r for r in bot if bs-40<=r[1]<bs and r[1]-r[0]<=7]
            if thin:
                a=thin[-1][1]+4; e=(near[-1][0] if near else bs)-4
                dens=float(prof[a:e].mean()) if e>a else 0.0
                rows.append((v,p,'bottom',thin[-1][1],(near[-1][0]+near[-1][1])//2 if near else bs-4,round(dens,3)))
    open(f'/home/user/work/seam_out/{v}.tsv','w').write('\n'.join('\t'.join(map(str,r)) for r in rows)+'\n')
    print(v,len(rows),flush=True)
