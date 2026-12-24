#!/usr/bin/env bash
# bash final.sh [samples]: final pictures -> renders/, and character.blend with textures, studio and camera packed inside; then a pose test of the rig
cd "$(dirname "$0")"; W="$(pwd -W 2>/dev/null || pwd)"; R="$W/renders"; n=${1:-128}
SAVE="$W/character.blend" bash run.sh work/full.blend beauty "$R/face_front.png" 0 -.08 1.495 0 0 1.6 190 1200 1200 $n "$R/face_three_quarter.png" 0 -.04 1.49 40 2 1.8 165 "$R/full_back.png" 0 0 .82 180 3 6 118 "$R/full_three_quarter.png" 0 0 .82 35 3 6 118 "$R/full_front.png" 0 0 .82 0 3 6 118 && bash run.sh character.blend pose "$R/pose_check.png"
