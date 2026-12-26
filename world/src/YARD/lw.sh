#!/bin/bash
# lw.sh   lawn with voxels and with area keeping, each in a map of its own, same cameras
cd "$(dirname $0)/../../../unreal/tools"; date +%T; MAXS=1700 TAIL=12 ./ue.sh ue_yard.py LAWNV+LAWN_SOIL LAWNA+LAWN_SOIL mats=0 also=plank wait=20 test=LIGHT,YARD,YARDGATE,PLANTS,TREES,EXTERIOR 2>&1 | grep -v "last batch" | cut -c1-230; date +%T
for v in V A; do MAP=/Game/Maps/Test_LAWN$v TAIL=9 ./shots.sh ../../world/src/YARD/s_lw$v.json 2>&1 | cut -c1-170; date +%T; done
