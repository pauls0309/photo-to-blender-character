#!/usr/bin/env bash
# bash shots.sh <name> [file.blend] [samples]: the fixed review set beside its references -> work/shots/<name>/sheet.png, outline.png
cd "$(dirname "$0")"; . ./env.sh; f=${2:-work/full.blend}; mkdir -p "work/shots/$1"
# two at a time: each takes about 2.5 GB of graphics memory, and a full card slows to a crawl
one(){ "$BLENDER" -b "$f" --python-exit-code 1 --python src/shots.py -- "$1" $2 $3 > "work/shots/$1/log_${2%%,*}.txt" 2>&1; }
one "$1" front,back,side,quarter ${3:-64} & one "$1" face,face34,pose ${3:-64} & wait
grep -hE "Error|Traceback|line [0-9]+, in" work/shots/$1/log_*.txt; "$GNM_PY" src/shots_sheet.py "$1"
