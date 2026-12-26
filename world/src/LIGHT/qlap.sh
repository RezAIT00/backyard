#!/bin/bash
# qlap.sh store|home [set]     alone on the machine, 2560x1440: qlap.py's laps, then its table (checks/LIGHT/ql_NAME/table_SET.txt)
cd "$HOME/demos/backyard-pov"; U=$(echo $1 | tr a-z A-Z); python world/src/LIGHT/qlap.py make $1 ${2:-a}
QUIET=1 MAXS=360 SPEED=walk LINES_MAX=12 AT="$(cat world/src/LIGHT/qlap_$1.txt)" OUT=$PWD/checks/LIGHT/ql_$1 MAP=/Game/Maps/Test_HERO_$U WALKPATH=world/src/LIGHT/qlap_$1.json bash -c "$(cat unreal/tools/walk.sh)" "$PWD/unreal/tools/walk.sh" time 2560 1440      # read as a whole: walk.sh was changed once while it was running, and the run was lost
python world/src/LIGHT/qlap.py read $1 ${2:-a} | tee checks/LIGHT/ql_$1/table_${2:-a}.txt
