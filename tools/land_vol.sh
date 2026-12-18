#!/bin/bash
# 落册一册（--no-publish）。用法: land_vol.sh <册> <包标签> <说明>。先 source env.sh；册号两位。
set -e
V=$1; L=$2; WHY=$3
export GUJI_ALLOW_NO_EVENTS=1 GUJI_AUTO_ONLINE_LISTS=0
cd "$GUJI_WORKSPACE"
rm -rf "$GUJI_PRODUCTS_DIR/$V"
guji products pack fetch $V --label $L | tail -1
guji products pack promote $V --label $L --why "$WHY" --note "WYG-三国志线" | tail -4
rm -rf "$GUJI_PRODUCTS_DIR/$V"; guji products pack fetch $V | tail -1
guji source pull $V | tail -1
guji uid advance $V | tail -1
guji uid anchor-fill $V --ai --write | tail -1
guji db sync | grep -E "unpushed" || true
guji db status | grep -A2 unpushed
guji land $V -w . --text-id 988g44mdch --apply --no-publish 2>&1 | tail -2
