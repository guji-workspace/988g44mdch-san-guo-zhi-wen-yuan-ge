#!/bin/bash
# p1_proc.sh <册> <结果包标签> [cv完整sha] —— P1 整册重放结果 → pack_cmp（对 main）→ 提 roundcheck（缺省 cv v0.12.1 64c0b9fc…）。不要 bash -x。
V=$1; L=$2; CVSHA=${3:-64c0b9fc8584148691871f87724783d1eb55b7c6}
cd /home/user/988g44mdch-san-guo-zhi-wen-yuan-ge
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
export PATH=$(ls -d /root/.guji/runtimes/manager-0.8.29-* | head -n1)/bin:$PATH GUJI_MANAGER_VERSION=0.8.29 PYTHONPATH=/home/user/gmdev:/home/user/cvdev GUJI_WORKSPACE=$PWD GUJI_ACTOR=WYG-三国志线 GUJI_JOBS_WHO=WYG GUJI_AUTO_ONLINE_LISTS=0 GUJI_DATA_HOME=${P1_DATA:-/home/user/work/dh4}
D=/home/user/work/pc/$V; rm -rf $D; mkdir -p $D/main $D/new
guji products pack fetch $V -w . --to $D/main 2>&1 | tail -1
guji products pack fetch $V -w . --label $L --to $D/new 2>&1 | tail -1
(cd $D && python3 /home/user/ai-team/domain/CV/A22/列尾版框带-GUJI-792-1215/pack_cmp.py $V main new > $D/pack_cmp.txt 2>&1; echo "pack_cmp exit $?"; tail -25 $D/pack_cmp.txt | cut -c1-200)
OUT=$(guji job submit --kind roundcheck --book $V --book-id 988g44mdch --rc-pack $L --rc-main main --cv $CVSHA --manager-min ${MGRMIN:-0.8.47} --why "三国志 $V P1 整册重放轮检（WYG，$L）" 2>&1 | tail -2)
echo "$OUT" | cut -c1-200
J=$(echo "$OUT" | grep -o "已排队 #[0-9]*" | grep -o "[0-9]*")
[ -n "$J" ] && printf "$V\tP1-roundcheck\t$J\t$(date -u +%FT%TZ)\t$L\n" >> 经验/批量单号.tsv
