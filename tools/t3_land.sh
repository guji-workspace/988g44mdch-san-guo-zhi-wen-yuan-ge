#!/bin/bash
export GUJI_AUTO_ONLINE_LISTS=0   # manager>=0.8.125 标 main 会对有待审文件的册自动落册，必须关（GM2 12-24）
# 用法: t3_land.sh <册>:<轮检单号>…   T3 页级钉子落册（--no-publish）。标签取台账 roundcheck-${KIND:-T3} 行第 6 列
cd /home/user/988g44mdch-san-guo-zhi-wen-yuan-ge
for pair in "$@"; do
  V=${pair%%:*}; J=${pair##*:}
  echo "=== $V $J $(date -u +%T)"
  L=$(awk -F"\t" -v v=$V -v j=$J -v k="${KIND:-T3}" '$1==v && $2=="roundcheck-"k && $3==j {l=$6} END{print l}' 经验/批量单号.tsv); [ -n "$L" ] || { echo 无标签 $V; continue; }
  tools/land_one.sh $V $L "${KIND:-T3} 页级重放（版框 hint）：轮检 gate 过、人裁掉格 0、仅钉过的列变化"
  printf "$V\tlanded-${KIND:-T3}\t$J\t$(date -u +%FT%TZ)\n" >> 经验/批量单号.tsv
done
echo ALLDONE
