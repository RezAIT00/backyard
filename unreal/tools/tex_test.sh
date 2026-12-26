#!/bin/bash
# tex_test.sh NAME store|home [walk.sh commands]   GAME: how sharp are textures while walking. NAME = folder in checks/GAME/tex
cd "$HOME/demos/backyard-pov/unreal/tools"; O=C:/Backyard/checks/GAME/tex/$1; mkdir -p $O; if [ $2 = store ]; then M=Test_HERO_STORE; t=7.3; else M=Test_HERO_HOME; t=14; fi
MAP=/Game/Maps/$M WALKPATH=../../world/src/MANAGER/walk_$2.json OUT=$O/$2 AT="${AT2:+$AT2#}$t|InvestigateTexture *" EXTRA="-ByTex $EXTRA" ./walk.sh video $O/$2.mp4 > $O/$2.txt 2>&1
ffmpeg -y -loglevel error -ss $t -i $O/$2.mp4 -frames:v 1 $O/$2.png; grep -E "exit|BYTEX|video memory|frame ms|gpu ms|Fatal" $O/$2.txt | cut -c1-230 | awk 'NR<9 || NR%6==0 || /BYWALK|Fatal/'
