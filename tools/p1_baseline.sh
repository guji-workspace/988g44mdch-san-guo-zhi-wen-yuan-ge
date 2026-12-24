#!/bin/bash
export GUJI_AUTO_ONLINE_LISTS=0   # manager>=0.8.125 标 main 会对有待审文件的册自动落册，必须关（GM2 12-24）
# p1_baseline.sh 册… —— P1 前基线：seg audit（tail_overrun）＋ --common3（字块过高／格高离群／对位串错），结果 /home/user/work/audit_c3/<册>/
# 要先 eval gsecrets（本脚本自己 eval，不要 bash -x）；产物包取 $PRODUCTS（缺省 /home/user/work/prod_new，须是现 main 包）。
cd /home/user/988g44mdch-san-guo-zhi-wen-yuan-ge
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
export GUJI_MANAGER_VERSION=0.8.29 PYTHONPATH=/home/user/gmdev:/home/user/cvdev GUJI_WORKSPACE=$PWD GUJI_DATA_HOME=${GUJI_DATA_HOME:-/home/user/work/dh3} GUJI_PRODUCTS_DIR=${PRODUCTS:-/home/user/work/prod_new} GUJI_ACTOR=WYG-三国志线 GUJI_JOBS_WHO=WYG
G=$(dirname $(ls -d /root/.guji/runtimes/manager-0.8.29-*/bin/python | head -1))/guji
for v in "$@"; do
  [ -f /home/user/work/audit_c3/$v/summary.json ] && { echo "$v 已有"; continue; }
  $G pipeline seg audit $v -w . --products $GUJI_PRODUCTS_DIR --scanners tail_overrun --overlays 0 --common3 --out /home/user/work/audit_c3/$v 2>&1 | tail -2 | head -1
done
