#!/bin/bash
# block.sh AREA houses... [look=cams s= w= h=]    one block of the street at the level of the grocer: Blender build (houses from house.py), then the bake. LOOK=1 = only build and pictures (blend name AREA_T), nothing baked
cd "$HOME/demos/backyard-pov/unreal/tools"; A=$1; shift; L=run_${A}_build.log
if [ -n "$LOOK" ]; then ./bl.sh - ../../world/src/TOWN/hero/store.py area=$A out=${A}_T "$@" > run_${A}_look.log 2>&1; grep -E "^T |SHOT|Error|Traceback|NO MODEL|^paint|^peel" run_${A}_look.log | cut -c1-220; exit; fi
./bl.sh - ../../world/src/TOWN/hero/store.py area=$A "$@" > $L 2>&1; grep -E "^T |Error|Traceback|NO MODEL" $L | cut -c1-200; grep -q "T saved $A" $L || { echo "BUILD FAILED"; tail -15 $L | cut -c1-300; exit 1; }
AREA=$A exec ../../world/src/TOWN/hero/bake.sh
