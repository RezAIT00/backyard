#!/bin/bash
# yd.sh SHOTS.json|- AREAS...   imports my areas (again for as long as another agent's game held files open, 4 tries), builds Test_YARD, takes the pictures. EXTRA=more levels for the map. Result in checks/YARD/run_NAME.txt (NAME = name of the shot list)
cd "$HOME/demos/backyard-pov/unreal/tools"; s=$1; shift; o=../../checks/YARD/run_$(basename $s .json).txt; date +%T > $o; w=LAWN,YARD,TREES,PLANTS,YARDGATE,LIFE${EXTRA:+,$EXTRA}
if [ $# -gt 0 ]; then for i in 1 2 3 4; do ./ue.sh ue_yard.py "$@" main=Test_YARD with=$w >> $o 2>&1; grep -q "Error saving\|could not save" "ue_ue_yard_$1.log" || break; echo "files were open, again" >> $o; grep -oE "(could not save|Error saving) \S+" "ue_ue_yard_$1.log" | sort -u | tail -5 >> $o; done; fi
[ "$s" != "-" ] && MAP=${MAP:-/Game/Maps/Test_YARD} ./shots.sh $s >> $o 2>&1; date +%T >> $o; tail -${TAIL:-40} $o | cut -c1-200
