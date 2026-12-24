#!/usr/bin/env bash
# bash run.sh <file.blend or ""> <step> [args]: runs src/<step>.py in Blender and prints only its own lines. The full log is work/log_<step>.txt
cd "$(dirname "$0")"; . ./env.sh; f=$1; s=$2; shift 2; mkdir -p work tex renders
"$BLENDER" -b ${f:+"$f"} --python-exit-code 1 --python "src/$s.py" -- "$@" > "work/log_$s.txt" 2>&1; r=$?
grep -E "^[A-Z]+ |^z |Error|error|  File|Traceback" "work/log_$s.txt" | grep -vE "INFO|Fra:|Saved"; exit $r
