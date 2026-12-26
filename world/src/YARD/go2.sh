#!/bin/bash
# go2.sh SHOTS MASTERS AREAS...   masters (a,b,c or -) first, then areas (mats=0), then the pictures in the home map
cd "$(dirname $0)/../../../unreal/tools"; S=$1; K=$2; shift; shift; [ "$K" = "-" ] && K=; date +%T; MAXS=1700 TAIL=40 ./ue.sh ue_yard.py $@ mats=0 wait=20 also=$K 2>&1 | grep -v "last batch" | grep -iE "BY|error|fail|warn" | cut -c1-230; date +%T
MAP=/Game/Maps/Test_HERO_HOME TAIL=3 ./shots.sh ../../world/src/YARD/$S.json 2>&1 | cut -c1-160; date +%T
