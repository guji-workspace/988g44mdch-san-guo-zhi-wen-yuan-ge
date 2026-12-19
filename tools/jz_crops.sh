#!/bin/bash
cd /home/user/988g44mdch-san-guo-zhi-wen-yuan-ge
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
RT=$(ls -d /root/.guji/runtimes/manager-0.8.29-* | head -n1)
export PATH=$RT/bin:$PATH GUJI_WORKSPACE=$PWD GUJI_ACTOR=WYG-三国志线 GUJI_JOBS_WHO=WYG GUJI_AUTO_ONLINE_LISTS=0
V=$1; shift
mkdir -p products; guji products pack fetch $V --to products --force >/dev/null 2>&1; guji source pull $V >/dev/null 2>&1
python3 tools/jz_crop_hits.py $V "$@"
rm -rf products/$V data_full/$V
