#!/bin/bash
export GUJI_AUTO_ONLINE_LISTS=0   # manager>=0.8.125 标 main 会对有待审文件的册自动落册，必须关（GM2 12-24）
export PATH=/root/.guji/runtimes/manager-0.7.38-f55bd2b2af10/bin:$PATH
export GUJI_DATA_TOKEN=$GUJI_DATA_TOKEN_READ GUJI_DATA_HOME=/home/user/work/dh2 GUJI_ACTOR=WYG GUJI_AUTO_BACKFILL=0
for spec in "988g25ri0x-hou-han-shu-wen-yuan-ge hhs 01 10 25" "988g44mdch-san-guo-zhi-wen-yuan-ge sgz 01 02 11" "988g02jb4n-jin-shu-wen-yuan-ge js 01 02 08 22"; do
  set -- $spec; d=/home/user/$1; k=$2; shift 2
  export GUJI_PRODUCTS_DIR=/home/user/work/prod_$k
  cd $d
  for v in "$@"; do
    echo "== $k $v border_detect all"; guji pipeline keben_body_v2 $v -w . --pages all --to border_detect --no-pack > /home/user/work/trial_${k}_${v}_bd.log 2>&1
    echo "== $k $v dev_set cell_shrink"; guji pipeline keben_body_v2 $v -w . --pages dev_set --to cell_shrink --no-pack > /home/user/work/trial_${k}_${v}_cs.log 2>&1
  done
done
echo TRIALS-DONE
