"""通用版 reg_vols：按册计划把 Commons 册 djvu 切成本书各册，逐册登记页表。
用法: reg_vols2.py <书id> <书名> <计划json> <册号,册号…(只登记这些)> [--dry-run]
需要 ../djvu/<Commons册>.djvu、../splits_<Commons册>.json、commons_imageinfo.json。令牌 GUJI_DATA_TOKEN 要正式档。"""
import sys, json
from pathlib import Path
from guji_manager.datastore import sources as S
from guji_manager import cli_source as C
BOOK, TITLE, planf, only = sys.argv[1:5]
only = {int(x) for x in only.split(',')}
dry = '--dry-run' in sys.argv
W = Path('/home/user/work')
allinfo = json.load(open('/home/user/ai-team/全书整理/二十四史/文渊阁元数据/data/commons_imageinfo.json'))
plan = json.load(open(planf))
pages_of = {k: allinfo[k]['pagecount'] for k in allinfo}
src = C._src()
rec_of = {}
def rec(name):
    if name not in rec_of:
        i = dict(allinfo[name]); i['n'] = name
        rec_of[name] = S.commons_source(W / 'djvu' / f'{name}.djvu', i)
    return rec_of[name]
zips = {}
def zip_of(name):
    if name not in zips:
        z = W / f'leaves_{name}.zip'
        if not z.exists(): S.djvu_to_zip(W / 'djvu' / f'{name}.djvu', z)
        zips[name] = z
    return zips[name]
for p in plan:
    no, name, a, b = p['no'], p['vol'], p['start'], p['end']
    if no not in only: continue
    vol = f'{no:02d}'
    r = dict(rec(name))
    first = min(q['no'] for q in plan if q['vol'] == name)
    if not dry:
        if no == first or 'r2' not in rec_of[name]:
            r['r2'] = S.store_original(src, BOOK, vol, r)
            rec_of[name]['r2'] = r['r2']
        else:
            r['r2'] = rec_of[name]['r2']
    rows = [dict(x, vol=vol) for x in json.load(open(W / f'splits_{name}.json')) if a <= x['ia_leaf'] <= b]
    skip = set(range(1, pages_of[name] + 1)) - set(range(a, b + 1))
    pages, blobs = S.build_from_zip(zip_of(name), splits=C._load_splits(rows, vol), skip=skip)
    print(f'册{vol}: {name} djvu {a}–{b}（{b-a+1} 页）→ {len(pages)} 个半叶页，{sum(len(x) for x in blobs.values())/1e6:.1f} MB', flush=True)
    if dry: continue
    table = S.new_table(BOOK, vol, ws=BOOK, book=vol, sources=[{'key': 's1', **r}], pages=pages, decoder='ddjvu')
    try:
        out = S.publish(src, table, blobs, by='WYG', why=f'《{TITLE}》文淵閣本按卷首分冊：第{no}册（Commons {name}冊.djvu 第{a}–{b}页，一页拆四个半叶）')
    except S.TableConflict:
        print(f'  册{vol} 已在 R2，沿用', flush=True); S.write_pointer(src, BOOK, vol, BOOK, vol); continue
    S.write_pointer(src, BOOK, vol, BOOK, vol)
    print(f'  ✓ 发布 {BOOK}/{vol} r{out["rev"]:03d}：{out["n_pages"]} 页', flush=True)
