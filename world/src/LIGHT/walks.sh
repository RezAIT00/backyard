#!/bin/bash
# walks.sh NAME store|home [commands,comma separated]     MANAGER's walk with my settings -> checks/LIGHT/fl/NAME_store.mp4
cd "$HOME/demos/backyard-pov"; n=$2; U=$(echo $n | tr a-z A-Z); CMDS="$3" OUT=$HOME/demos/backyard-pov/checks/LIGHT/fl/$1_$n MAP=/Game/Maps/Test_HERO_$U WALKPATH=world/src/MANAGER/walk_$n.json unreal/tools/walk.sh video checks/LIGHT/fl/$1_$n.mp4 1920 1080
