#!/bin/bash
# main.sh                    rebuilds /Game/Maps/Main from every area level
# main.sh Test_CREEK CREEK WORLD    a private test map with only these areas plus the light. Then: MAP=/Game/Maps/Test_CREEK ./shots.sh ...
cd "$HOME/demos/backyard-pov/unreal/tools"; n=${1:-Main}; shift; BY_RM=$(cygpath -am ../Backyard/Content/Maps/$n.umap) ./ue.sh ue_main.py $n "$@"
