#!/bin/bash
# comp.sh: repairs the smeared corner posts of the compost bin (MANAGER's yes of 25 Dec 20:02: only 22:00 to 00:30, only after GAME's go). Backup, repair, import, pictures.
cd "$(dirname "$0")/../../.."; R=checks/YARD; B=$R/before22; h=$(date +%H%M); [ "$1" = go ] || { echo "say: comp.sh go"; exit 1; }
if [ $((10#$h)) -lt 2200 ] && [ $((10#$h)) -gt 30 ]; then echo "too early: $h"; exit 1; fi
set -e; [ -d $B ] && { echo "$B is there already, look first"; exit 1; }; mkdir -p $B; cp -p unreal/export/tex/YARD_5_*.png unreal/Backyard/Content/YARD/Textures/T_YARD_5_*.uasset unreal/Backyard/Content/YARD/Meshes/YARD_compost_boards.uasset unreal/Backyard/Content/Maps/YARD.umap $B/
python world/src/YARD/narrow.py only=YARD_compost_boards; set +e
cd unreal/tools; R=../../$R; MAXS=1700 TAIL=60 ./ue.sh ue_yard.py "@YARD:only=YARD_compost_boards" mats=0 wait=20 > $R/run_t23i.txt 2>&1; grep -hE "rror|NOT SAVED|meshes|FAILED|STILL" $R/run_t23i.txt | cut -c1-190; ls -la --time-style=+%T ../Backyard/Content/Maps/YARD.umap ../Backyard/Content/YARD/Textures/T_YARD_5_*.uasset
MAP=/Game/Maps/Test_HERO_HOME TAIL=40 ./shots.sh $R/s_t23.json > $R/run_t23.txt 2>&1; grep BYSHOT $R/run_t23.txt | cut -c1-140; date +%T
