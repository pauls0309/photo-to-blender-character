#!/usr/bin/env bash
# bash round.sh <name> [first stage] [samples]: build from that stage, then the review shots
cd "$(dirname "$0")"; bash build.sh ${2:-body} && bash shots.sh "$1" work/full.blend ${3:-24} | grep -vE "HIPEW|width ref"
