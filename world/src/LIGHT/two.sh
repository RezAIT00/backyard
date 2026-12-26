#!/bin/bash
# two.sh NAME store|home FROM TO [cmds]     part of MANAGER's walk, the same raw frames written twice: NAME.mp4 (as always) and NAME_hq.mp4 (hardly compressed) -> checks/LIGHT/fl
cd "$HOME/demos/backyard-pov"; export BY_REAL_FFMPEG="$(cygpath -w "$(which ffmpeg)")"; U=$(echo $2 | tr a-z A-Z); PATH="$PWD/world/src/LIGHT/ff:$PATH" FROM=$3 TO=$4 CMDS="$5" OUT=$PWD/checks/LIGHT/fl/$1 MAP=/Game/Maps/Test_HERO_$U WALKPATH=world/src/MANAGER/walk_$2.json unreal/tools/walk.sh video checks/LIGHT/fl/$1.mp4 1920 1080
