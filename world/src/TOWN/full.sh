#!/bin/bash
# full.sh [shots.json]   whole TOWN: Blender build, bake, import, pictures. Logs run_TOWN_build.log, run_TOWN.log, run_TOWN_import.log in unreal/tools
cd C:/Backyard/unreal/tools
./bl.sh - ../../world/src/TOWN/build.py > run_TOWN_build.log 2>&1; grep -q "T saved TOWN" run_TOWN_build.log || { echo BUILD FAILED; tail -15 run_TOWN_build.log; exit 1; }
tail -3 run_TOWN_build.log | cut -c1-200; ./bake.sh TOWN; grep -q "DONE meshes" run_TOWN.log || { echo BAKE FAILED; tail -12 run_TOWN.log; exit 1; }
[ "$1" = nobuild ] || MAXS=2400 ./hero.sh STORE ${1:--} ue_area.py TOWN inc=1 > run_TOWN_import.log 2>&1; tail -20 run_TOWN_import.log | cut -c1-200
