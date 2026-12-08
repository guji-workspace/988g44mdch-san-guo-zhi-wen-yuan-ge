#!/bin/bash
R=/root/.guji/runtimes/manager-0.7.38-f55bd2b2af10; export PATH=$R/bin:$PATH GUJI_DATA_TOKEN=$GUJI_DATA_TOKEN_READ GUJI_DATA_HOME=/home/user/work/dh2 GUJI_ACTOR=WYG GUJI_AUTO_BACKFILL=0 GUJI_ALLOW_NO_EVENTS=1 GUJI_PRODUCTS_DIR=/home/user/work/prod_sgz2
cd /home/user/988g44mdch-san-guo-zhi-wen-yuan-ge
for v in "$@"; do echo "== $v $(date +%T)"; guji pipeline keben_body_v2 $v -w . --no-pack --pages all $EXTRA > /home/user/work/full_sgz_$v.log 2>&1; echo "rc=$? $(date +%T)"; done; echo FULL-DONE
