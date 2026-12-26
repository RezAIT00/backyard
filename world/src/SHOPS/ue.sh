#!/bin/bash
# ue.sh AREA [blend script]  -> build in Blender, bake, import, test map AREA + LIGHT + WORLD + TOWN
cd "$(dirname "$0")/../../../unreal/tools"; A=$1; L=../../checks/SHOPS/$A.log; : > $L
[ -n "$2" ] && { ./bl.sh - ../../world/src/SHOPS/$2 >> $L 2>&1 || { tail -5 $L; exit 1; }; }
./bake.sh $A >> $L 2>&1 && ./ue.sh ue_area.py $A inc=1 >> $L 2>&1; grep -E "^BY|FAILED|Error|error" $L | tail -${T:-6}
