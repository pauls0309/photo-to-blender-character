#!/usr/bin/env bash
# bash all.sh [all|fit|clothes|head|hair]: rebuilds from that stage on, in order: fit (reference pictures), clothes (body + outfit; needs no pictures), head, hair. The result is work/full.blend
cd "$(dirname "$0")"; . ./env.sh; set -e; py(){ [ -x "$GNM_PY" ] || { echo "GNM Python not found: run setup.ps1 or set GNM_PY (SETUP.md)"; exit 1; }; "$GNM_PY" "$@"; }
need(){ for i in 1 2 4; do [ -f refs/bone$i.png ] || { echo "refs/bone$i.png is missing: see refs/README.md"; exit 1; }; done; }
mkdir -p work/head tex
fit(){ need; py src/crops.py; py src/fit.py head; py src/over.py head; }
clothes(){ py src/textures.py & bash run.sh "" body; wait $!; bash run.sh work/body.blend outfit; }
head(){ need; py src/head.py; bash run.sh work/outfit.blend head_build; }
hair(){ bash run.sh work/head.blend hair; bash run.sh work/hair.blend headwear; }
case "${1:-all}" in all) fit; clothes; head; hair;; fit|clothes|head|hair) $1;; *) echo "all, fit, clothes, head or hair"; exit 1;; esac
