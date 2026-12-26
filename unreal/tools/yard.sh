#!/bin/bash
# yard.sh SHOTS.json AREAS...   one Unreal run that imports my areas and builds Test_YARD, then the pictures. Result in checks/YARD/run.txt
cd "$HOME/demos/backyard-pov/unreal/tools"; o=../../checks/YARD/run.txt; s=$1; shift; date +%T > $o
[ $# -gt 0 ] && ./ue.sh ue_yard.py "$@" main=Test_YARD with=LAWN,YARD,TREES,PLANTS,YARDGATE${EXTRA:+,$EXTRA} >> $o 2>&1
MAP=/Game/Maps/Test_YARD ./shots.sh $s >> $o 2>&1; date +%T >> $o; tail -${TAIL:-40} $o | cut -c1-200
