#!/bin/bash
# go.sh SHOTS AREAS...   import my areas (mats=0), then the pictures in the home map
cd "$(dirname $0)/../../../unreal/tools"; S=$1; shift; date +%T; MAXS=1500 TAIL=14 ./ue.sh ue_yard.py $@ mats=0 wait=20 2>&1 | grep -v "^LogBy: Display: BY .*last batch" | cut -c1-230; date +%T
MAP=/Game/Maps/Test_HERO_HOME TAIL=3 ./shots.sh ../../world/src/YARD/$S.json 2>&1 | cut -c1-160; date +%T
