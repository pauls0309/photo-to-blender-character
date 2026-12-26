#!/usr/bin/env bash
# bash look.sh <file.blend> <name> [samples]: whole figure, head and face, rendered side by side -> work/<name>_body.png, work/<name>_head.png, work/<name>_face.png
cd "$(dirname "$0")"; . ./env.sh; W="$(pwd -W 2>/dev/null || pwd)/work"; n=${3:-32}; t=work/$2
B(){ "$BLENDER" -b "$1" --python-exit-code 1 --python src/beauty.py -- "${@:2}" >> "$t.log" 2>&1; }; : > "$t.log"
(B "$1" "$W/$2_1.png" 0 0 .82 0 3 6 118 620 1100 $n "$W/$2_2.png" 0 0 .82 90 3 6 118 "$W/$2_3.png" 0 0 .82 180 3 6 118 "$W/$2_4.png" 0 0 .82 35 3 6 118; "$GNM_PY" src/sheet.py work/$2_body.png 1100 $t""_1.png $t""_2.png $t""_3.png $t""_4.png) &
(B "$1" "$W/$2_5.png" 0 -.02 1.475 0 0 2.6 180 620 760 $n "$W/$2_6.png" 0 -.02 1.475 90 0 2.6 180 "$W/$2_7.png" 0 -.02 1.475 180 0 2.6 180 "$W/$2_8.png" 0 -.02 1.475 38 0 2.6 180; "$GNM_PY" src/sheet.py work/$2_head.png 760 $t""_5.png $t""_6.png $t""_7.png $t""_8.png) &
(bash cmp.sh "$1" "$2_c" $n >> "$t.log" 2>&1; mv "$t""_c.png" "$t""_face.png") & wait; grep -E "Error|Traceback" "$t.log"; ls work/$2_*.png | grep -E "body|head|face"
