#!/bin/bash
# 用法: jz_scan_vol.sh <册…>   取包＋原图→扫 R1→清盘（每册一次）
cd /home/user/988g44mdch-san-guo-zhi-wen-yuan-ge
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
RT=$(ls -d /root/.guji/runtimes/manager-0.8.29-* | head -n1)
export PATH=$RT/bin:$PATH GUJI_WORKSPACE=$PWD GUJI_ACTOR=WYG-三国志线 GUJI_JOBS_WHO=WYG GUJI_AUTO_ONLINE_LISTS=0
mkdir -p ${JZ_OUT:-/home/user/jz_out}
for V in "$@"; do
  [ -s ${JZ_OUT:-/home/user/jz_out}/$V.tsv ] && [ "$(head -c1 ${JZ_OUT:-/home/user/jz_out}/$V.tsv)" ] && continue
  mkdir -p products; guji products pack fetch $V --to products --force >/dev/null 2>&1; guji source pull $V >/dev/null 2>&1
  python3 tools/jz_boundary_scan.py $V --out ${JZ_OUT:-/home/user/jz_out}/$V.tsv | head -n1 >> ${JZ_OUT:-/home/user/jz_out}/summary.log
  rm -rf products/$V data_full/$V
done
echo DONE "$@" >> ${JZ_OUT:-/home/user/jz_out}/summary.log
