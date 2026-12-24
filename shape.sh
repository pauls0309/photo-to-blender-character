#!/usr/bin/env bash
# bash shape.sh: face shape only, in seconds, no Blender -> work/shape2.png (clay face | laid over the reference). Use it while moving points in src/warp.py
cd "$(dirname "$0")"; . ./env.sh; "$GNM_PY" src/head.py --shape; "$GNM_PY" - <<'F'
from PIL import Image
a=Image.open('refs/bone1.png').convert('RGB').crop((68,106,347,385)).resize((900,900),Image.LANCZOS); a.save('work/ref900.png'); b=Image.open('work/shape.png').convert('RGB'); c=(150,180,750,780); o=Image.new('RGB',(1400,700)); o.paste(b.crop(c).resize((700,700)),(0,0)); o.paste(Image.blend(a,b,.5).crop(c).resize((700,700)),(700,0)); o.save('work/shape2.png')
F
