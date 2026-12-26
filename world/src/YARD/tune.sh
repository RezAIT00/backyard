#!/bin/bash
# tune.sh SHOTS MATERIAL...   rebuild my masters, take SHOTS.json in the home map, all in one go
cd "$(dirname $0)/../../../unreal/tools"; S=$1; shift; date +%T; MAXS=1200 TAIL=6 ./ue.sh ue_yard_materials.py $@ 2>&1 | cut -c1-200; date +%T
MAP=/Game/Maps/Test_HERO_HOME TAIL=4 ./shots.sh ../../world/src/YARD/$S.json 2>&1 | cut -c1-160; date +%T
