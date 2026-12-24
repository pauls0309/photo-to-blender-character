#!/usr/bin/env bash
# bash cmp.sh <file.blend> <name> [samples]: the face through the reference's own camera -> work/<name>.png (reference | with hair | bare | half and half) and work/<name>_big.png
cd "$(dirname "$0")"; . ./env.sh; bash run.sh "$1" facecmp "$2" "${3:-32}" && "$GNM_PY" src/facecmp_sheet.py "$2"
