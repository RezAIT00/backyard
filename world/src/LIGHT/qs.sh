#!/bin/bash
# qs.sh [check]     see qs.py. check = the path with physics and no picture (own lane, no graphics card)
cd "$HOME/demos/backyard-pov"; python world/src/LIGHT/qs.py make; export MAP=/Game/Maps/Test_HERO_STORE WALKPATH=world/src/LIGHT/qs_path.json SPEED=walk
if [ "$1" = check ]; then OUT=$PWD/checks/LIGHT/qs/check unreal/tools/walk.sh check; exit; fi
QUIET=soft MAXS=360 LINES_MAX=12 AT="$(cat world/src/LIGHT/qs_at.txt)" OUT=$PWD/checks/LIGHT/qs bash -c "$(cat unreal/tools/walk.sh)" "$PWD/unreal/tools/walk.sh" time 2560 1440
python world/src/LIGHT/qs.py read | tee checks/LIGHT/qs/table.txt
