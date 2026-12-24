#!/bin/bash
export GUJI_AUTO_ONLINE_LISTS=0   # manager>=0.8.125 标 main 会对有待审文件的册自动落册，必须关（GM2 12-24）
# cq_scan_vol.sh 册… —— cut-gate（cellq_v1）全册扫描，缺省 --min 0.3，结果写 seg-hardgate/cq/<册>.tsv（P0-E，三国志线）
# 要求：本机已有该册 main 包的 row_segment／cell_shrink 在 $PRODUCTS（缺省 /home/user/work/prod_new）；cv 用 $CVDEV（缺省 /home/user/cvdev，装 torch 的 manager 运行时 python）
# 不要对本脚本用 bash -x（env.sh 里 eval 会把令牌打进输出）
WS=/home/user/988g44mdch-san-guo-zhi-wen-yuan-ge
PRODUCTS=${PRODUCTS:-/home/user/work/prod_new}
CVDEV=${CVDEV:-/home/user/cvdev}
PY=$(ls -d /root/.guji/runtimes/manager-0.8.29-*/bin/python | head -1)
mkdir -p $WS/seg-hardgate/cq
for v in "$@"; do
  PYTHONPATH=$CVDEV GUJI_WORKSPACE=$WS GUJI_DATA_HOME=${GUJI_DATA_HOME:-/home/user/work/dhT} \
    $PY $CVDEV/scripts/cellq_scan.py -w $WS --book $v --products $PRODUCTS --net cellq_v1 --min 0.3 \
      --out $WS/seg-hardgate/cq/$v.tsv 2>&1 | tail -2
done
