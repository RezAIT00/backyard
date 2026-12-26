#!/bin/bash
# go.sh [m] [part ...]    m = also rebuild the master materials. Blender build -> bake -> Unreal area -> test map
cd "$HOME/demos/backyard-pov/unreal/tools"; [ "$1" = m ] && { shift; ./ue.sh ue_creek_materials.py x; ./ue.sh ue_creek_life.py x; }
./bl.sh - ../../world/src/CREEK/build.py "$@" | grep -E "BY|Error|error|Trace|File|line" && ./bake.sh CREEK && ./ue.sh ue_area.py CREEK inc=1 | grep -E 'BY CREEK (meshes|actors)|Error|exit' | tail -8
[ -n "$MAP" ] || ./main.sh Test_CREEK CREEK WORLD FLORA | tail -5
