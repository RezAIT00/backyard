#!/bin/bash
# bake.sh      bakes world/blend/HS_TOWN.blend and fills the gaps of the sheets. A bake counts only when its log has the DONE line and no ERROR: when the machine runs out of memory Blender dies without the word ERROR and leaves half of the sheets new, half old. Then once more, at most 3 times.
cd "$HOME/demos/backyard-pov/unreal/tools"; N=${AREA:-HS_TOWN}; L=run_$N.log
for i in 1 2 3; do
 ATLAS=${ATLAS:-4096} ./bake.sh $N > /dev/null
 if grep -qE "^X $N .*DONE" $L && ! grep -qE "ERROR|Error  |Malloc returns null|crash.txt" $L; then grep -E "WARN|waited|DONE" $L | cut -c1-200; (cd ../..; python world/src/HOUSE/fillgaps.py $N); echo "BAKE OK, try $i, $(date +%H:%M)"; exit 0; fi
 echo "try $i failed $(date +%H:%M):"; grep -m3 -E "ERROR|Error  |Malloc returns null|Traceback" $L | cut -c1-200; cp $L run_HS_TOWN_failed$i.log
done
echo "BAKE FAILED, DO NOT IMPORT"; exit 1
