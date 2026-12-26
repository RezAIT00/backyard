#!/bin/bash
# abfilm.sh store|home   films walk_ab_NAME once with the settings changing on every pass -> checks/LIGHT/fl/ab_NAME.mp4
cd "$HOME/demos/backyard-pov"; n=$1; U=$(echo $n | tr a-z A-Z); AT="$(python world/src/LIGHT/walk_ab.py $n)" OUT=$HOME/demos/backyard-pov/checks/LIGHT/fl/$n MAP=/Game/Maps/Test_HERO_$U WALKPATH=world/src/LIGHT/walk_ab_$n.json unreal/tools/walk.sh video checks/LIGHT/fl/ab_$n.mp4 1920 1080
