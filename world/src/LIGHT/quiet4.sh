#!/bin/bash
# quiet4.sh home|store     alone on the machine, 2560x1440: the same lap four times, mirrors with coarse and fine meshes in turn (lap4_*.json, lap4_*.txt) -> checks/LIGHT/q4_NAME/frames.csv, then lap4.py
cd "$HOME/demos/backyard-pov"; U=$(echo $1 | tr a-z A-Z); QUIET=1 MAXS=360 SPEED=walk AT="$(cat world/src/LIGHT/lap4_$1.txt)" OUT=$PWD/checks/LIGHT/q4_$1 MAP=/Game/Maps/Test_HERO_$U WALKPATH=world/src/LIGHT/lap4_$1.json unreal/tools/walk.sh time 2560 1440
