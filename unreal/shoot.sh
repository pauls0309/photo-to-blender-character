#!/usr/bin/env bash
# bash unreal/shoot.sh: pictures of the open Unreal level -> work/ue_body.png, work/ue_face.png
cd "$(dirname "$0")/.."; . ./env.sh; (cd unreal; timeout 115 python -X utf8 ue_py.py shot.py | cut -c1-300)
"$GNM_PY" src/sheet.py work/ue_body.png 1100 work/ue/front.png work/ue/quarter.png work/ue/back.png & "$GNM_PY" src/sheet.py work/ue_face.png 900 work/ue/face.png work/ue/face34.png & wait
