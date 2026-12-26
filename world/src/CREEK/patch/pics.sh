#!/bin/bash
# pics.sh   pictures of the patch: once to measure (the eye as it is on arrival), once with the eye that has lived in the woods for some minutes -> checks/CREEK/ue + _u.jpg
cd /c/Backyard/unreal/tools; K=../../checks/CREEK; P=../../world/src/CREEK/patch; export MAP=/Game/Maps/Test_CREEKP
./shots.sh $K/patch_cams.json | grep -E "BYSHOT|FAILED|exit [1-9]" | cut -c22-200; cp $K/ue/report.txt $K/ue/report_auto.txt; C:/Python314/python.exe $P/live.py "$@"
./shots.sh $K/patch_live.json | grep -E "FAILED|exit [1-9]"; cd $K/ue; C:/Python314/python.exe ../../../world/src/CREEK/patch/sheet.py ../_u.jpg 2 1120 {a_up,b_down,c_water,d_low,e_path,f_back,g_trees,h_ground}.png
