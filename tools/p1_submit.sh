#!/bin/bash
# p1_submit.sh <册…> [DRY=1] —— P1 统一整册重放：册 yaml cv_version 换 0.12.1（与重放同时）、db sync、提 rerun 单（cv v0.12.1，base main，按指纹能跳就跳）。
# 书层配置（groups.config: wenyuange@25、page_switches 收书层、清同值键）已在书层完成，见 ai-team P1预备-三国志.md。
# 用法：bash tools/p1_submit.sh 14 13 02；DRY=1 只打印不提交。数据目录用 $P1_DATA（缺省 /home/user/work/dh4，须先 db pull）。不要 bash -x（会打印令牌）。
cd /home/user/988g44mdch-san-guo-zhi-wen-yuan-ge
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
RT=$(ls -d /root/.guji/runtimes/manager-0.8.29-* | head -n1)
export PATH=$RT/bin:$PATH GUJI_MANAGER_VERSION=0.8.29 PYTHONPATH=/home/user/gmdev:/home/user/cvdev GUJI_WORKSPACE=$PWD GUJI_ACTOR=WYG-三国志线 GUJI_JOBS_WHO=WYG GUJI_AUTO_ONLINE_LISTS=0
export GUJI_DATA_HOME=${P1_DATA:-/home/user/work/dh4}
CV=${P1_CV:-v0.12.3}   # 12-21 21:25Z 统一口径：新提单用 0.12.3（grid 书产物同 0.12.1），已跑 0.12.1 的册照常落；册 yaml 写实际跑的版本
for V in "$@"; do
  Y=$GUJI_DATA_HOME/main/988g44mdch/books/$V.yaml
  python3 - "$Y" "${CV#v}" <<'PY'
import re,sys
p,ver=sys.argv[1],sys.argv[2]
s=open(p,encoding='utf-8').read()
s2=re.sub(r'^cv_version:.*$',f'cv_version: "{ver}"',s,count=1,flags=re.M)
if s2!=s: open(p,'w',encoding='utf-8').write(s2)
PY
  if [ -n "$DRY" ]; then echo "$V dry: cv_version → ${CV#v}"; continue; fi
  guji db sync -w . 2>&1 | grep -E 'Refused|拒|Error' | head -2
  OUT=$(guji job submit --kind rerun --book $V --book-id 988g44mdch --corpus 6 --cv $CV --manager-min ${MGRMIN:-0.8.57} --base main --no-force --note "WYG三国志线 P1 整册重放（$CV＋wenyuange@25）" --why "三国志 P1 统一整册重放 $V（cv $CV、组 @25、书层配置整理）" 2>&1)
  J=$(echo "$OUT" | grep -o "已排队 #[0-9]*" | grep -o "[0-9]*")
  echo "$V P1 job=$J"
  [ -n "$J" ] && printf "$V\tP1-rerun\t$J\t$(date -u +%FT%TZ)\n" >> 经验/批量单号.tsv || echo "$OUT" | tail -n 4
done
