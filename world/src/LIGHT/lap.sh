#!/bin/bash
# lap.sh NAME     same lap in the garden five times in one film, another picture smoothing in every lap (lap.json, lap_at.txt) -> checks/LIGHT/fl/NAME.mp4
cd "$HOME/demos/backyard-pov"; AT="$(cat world/src/LIGHT/lap_at.txt)" OUT=$HOME/demos/backyard-pov/checks/LIGHT/fl/$1 MAP=/Game/Maps/Test_HERO_HOME WALKPATH=world/src/LIGHT/lap.json unreal/tools/walk.sh video checks/LIGHT/fl/$1.mp4 1920 1080
