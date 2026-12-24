#!/bin/bash
export GUJI_AUTO_ONLINE_LISTS=0   # manager>=0.8.125 标 main 会对有待审文件的册自动落册，必须关（GM2 12-24）
# 页级重放结果 → pack_cmp（对 main）→ 提 roundcheck。用法: proc_replay.sh <册> <结果包标签>  （先 source env.sh）
V=$1; L=$2; D=/home/user/work/pc/$V; rm -rf $D; mkdir -p $D/main $D/new
cd "$GUJI_WORKSPACE"
guji products pack fetch $V -w . --to $D/main 2>&1 | tail -1
guji products pack fetch $V -w . --label $L --to $D/new 2>&1 | tail -1
(cd $D && python3 /home/user/ai-team/domain/CV/A22/列尾版框带-GUJI-792-1215/pack_cmp.py $V main new; echo "pack_cmp exit $?")
guji job submit --kind roundcheck --book $V --book-id 988g44mdch --rc-pack $L --rc-main main --cv e225b0bad1e6e610056ab90b8f38c04fe28150e5 --manager-min 0.8.24 --why "三国志$V row_offset 页级重放轮检（WYG）" 2>&1 | tail -1 | cut -c1-60
rm -rf $D
