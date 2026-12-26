#!/usr/bin/env bash
# bash shots.sh <name> [file.blend] [samples]: the fixed review set beside its references -> work/shots/<name>/sheet.png, outline.png
cd "$(dirname "$0")"; . ./env.sh; f=${2:-work/full.blend}; mkdir -p "work/shots/$1"
for s in front,back side,quarter face,face34 pose; do "$BLENDER" -b "$f" --python-exit-code 1 --python src/shots.py -- "$1" $s ${3:-64} > "work/shots/$1/log_${s%%,*}.txt" 2>&1 & done; wait
grep -hE "Error|Traceback|line [0-9]+, in" work/shots/$1/log_*.txt; "$GNM_PY" src/shots_sheet.py "$1"
