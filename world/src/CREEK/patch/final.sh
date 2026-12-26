#!/bin/bash
# final.sh    every Unreal picture of the patch between two real photos -> checks/CREEK/sheet_water.jpg (on the bridge, at the water) and sheet_path.jpg (path both ways, up into the trees)
cd /c/Backyard/checks/CREEK/ue; P="C:/Python314/python.exe ../../../world/src/CREEK/patch/trio.py"
$P ../sheet_water.jpg 420 a_up.png Grays_Run_Revisited_2 Brunnerdale_Run_Hike_4  b_down.png Grays_Run_1 Brunnerdale_Run_Hike_2  c_water.png Riffle_Run_4 Riffle_Run_5  d_low.png Bridge_over_Boston 2017_09_02
$P ../sheet_path.jpg 420 e_path.png Black_Forest_Trail_Revisited_14 Old_Loggers_Path_4  f_back.png Cherry Black_Forest_Trail_Revisited_12  g_trees.png up_Leaves up_2020  h_ground.png Black_Forest_Trail_Revisited_13 Old_Loggers_Path_6
