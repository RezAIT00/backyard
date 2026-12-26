#!/bin/bash
# walks.sh   GAME's robot through the garden: the round (passage, gate, lawn, shed) and the probe (into trunks, bird bath, shed, fence: each MUST stop it). Results checks/YARD/walk_*.txt
cd "$HOME/demos/backyard-pov/world/src/YARD"; for n in ${1:-round probe}; do MAP=${MAP:-/Game/Maps/Test_HERO_HOME} WALKPATH=walk_$n.json OUT=C:/Backyard/checks/YARD/walk_$n LINES_MAX=60 ../../../unreal/tools/walk.sh check > ../../../checks/YARD/walk_$n.txt 2>&1 & done; wait; date +%T
