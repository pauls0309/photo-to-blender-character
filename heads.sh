#!/usr/bin/env bash
# bash heads.sh <file.blend> <name> [samples]: front, side, back and three-quarter head -> work/<name>.png
cd "$(dirname "$0")"; . ./env.sh; n=${3:-32}; O=work; W="$(pwd -W 2>/dev/null || pwd)/work"
bash run.sh "$1" beauty "$W/$2_f.png" 0 -.02 1.475 0 0 2.6 180 620 760 $n "$W/$2_s.png" 0 -.02 1.475 90 0 2.6 180 "$W/$2_b.png" 0 -.02 1.475 180 0 2.6 180 "$W/$2_q.png" 0 -.02 1.475 38 0 2.6 180
"$GNM_PY" src/sheet.py $O/$2.png 760 $O/$2_f.png $O/$2_s.png $O/$2_b.png $O/$2_q.png
