#!/bin/bash
export GUJI_AUTO_ONLINE_LISTS=0   # manager>=0.8.125 标 main 会对有待审文件的册自动落册，必须关（GM2 12-24）
# 用法: ws_init.sh <工作区目录> <书id> <册号...>
export PATH=/root/.guji/runtimes/manager-0.7.38-f55bd2b2af10/bin:$PATH
export GUJI_DATA_TOKEN=$GUJI_DATA_TOKEN_PROD GUJI_DATA_HOME=/home/user/work/dh2 GUJI_ACTOR=WYG
ws=$1; id=$2; shift 2
cd $ws
guji db init -w . 2>&1 | tail -2
guji corpus init -w . --base latest 2>&1 | tail -1
for v in "$@"; do
  sed -i 's/^cv_version: "0.10.31"/cv_version: "0.10.31"\ncorpus: 1          # 总号 1 = 底库 b37 + 书库 v1（开书 12-04）/' /home/user/work/dh2/main/$id/books/$v.yaml
  guji corpus pin -w . --vol $v --from-n 1 --global-ver 37 --book-ver 1 --note "开书：底库 b37 + 书库 v1" 2>&1 | tail -1
  guji corpus verify -w . --vol $v 2>&1 | grep -E 'clean|✗'
done
guji db push -w . 2>&1 | grep -E "uploaded|problems|✗" | head -3
guji db status -w . 2>&1 | grep -E "behind|unpushed"
