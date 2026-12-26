#!/bin/bash
# run.sh STEPS cams...   steps: b build, k bake, i import (repeats while files are locked), m test map, s pictures.   e.g. MAPB="WORLD SIGNS" ./run.sh bkims townhall square
# leading [q] lines and errors only. Pictures in checks/TOWN/ue
S=$1; shift; J=${J:-town_a}; cd C:/Backyard/unreal/tools
[[ $S == *b* ]] && ./bl.sh - ../../world/src/TOWN/build.py 2>&1 | grep -i "error\|Trace\|T saved" | tail -4 | cut -c1-300
[[ $S == *k* ]] && ./bake.sh TOWN 2>&1 | grep -v "^$" | tail -3 | cut -c1-300
if [[ $S == *i* ]]; then for t in 1 2 3 4 5; do ./ue.sh ue_area.py TOWN ${INC-inc=1} 2>&1 | grep "BY TOWN" | tail -3 | cut -c1-200; n=$(grep -c "Error saving\|could not save" ue_ue_area_TOWN.log); [ "$n" = 0 ] && { echo "all saved"; break; }; echo "locked: $n, again"; sleep 8; done; fi
[[ $S == *m* ]] && ./main.sh Test_TOWN TOWN ${MAPB:-WORLD} 2>&1 | grep "BY\|rror" | tail -12 | cut -c1-160
[[ $S == *s* ]] && { python ../../world/src/TOWN/shots.py $J.json "$@"; MAP=${MAP:-/Game/Maps/Test_TOWN} ./shots.sh $J.json 2>&1 | grep "BYSHOT\|rror" | cut -c1-200; }
date +%H:%M:%S
