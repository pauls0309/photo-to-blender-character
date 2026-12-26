#!/usr/bin/env bash
# bash build.sh [body|outfit|head_build|hair|headwear]: from that stage on; independent stages run side by side; stops at the first failure -> work/full.blend
cd "$(dirname "$0")"; . ./env.sh; set -eo pipefail; from=${1:-body}
"$GNM_PY" -m py_compile src/*.py                                     # a typo fails here, in a second
st(){ bash run.sh "$1" "$2" > "work/out_$2.txt" 2>&1 || { cat "work/out_$2.txt"; exit 1; }; grep -E "cuff|pieces|locks|HEADWEAR|BODY height" "work/out_$2.txt" | cut -c1-110 || true; }
bg(){ "$GNM_PY" "src/$1.py" > "work/log_py_$1.txt" 2>&1; }
case $from in body|outfit) bg textures & t=$!; bg head & h=$!; [ $from = body ] && st "" body; wait $t || { tail -5 work/log_py_textures.txt; exit 1; }; st work/body.blend outfit; wait $h || { tail -5 work/log_py_head.txt; exit 1; };; esac
case $from in head_build) bg head || { tail -5 work/log_py_head.txt; exit 1; };; esac
case $from in body|outfit|head_build) st work/outfit.blend head_build;; esac
case $from in headwear) ;; *) st work/head.blend hair;; esac
st work/hair.blend headwear
