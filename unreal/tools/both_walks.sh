#!/bin/bash
# both_walks.sh OUTFOLDER    GAME: the frame times of both patches as they are now (HOME 16 GB, STORE), and the whole walk of the finished game build/Home, one quiet moment. Start: python q.py quiet --max 360 -- "C:/Program Files/Git/bin/bash.exe" both_walks.sh OUT
cd "$HOME/demos/backyard-pov/unreal/tools"; export MSYS2_ARG_CONV_EXCL='*'; S=C:/Backyard/world/src/MANAGER; export EACH=100
./variants.sh $1/home Test_HERO_HOME $S/walk_home.json 28 "g16=cmd:by.VideoMemory 16000"
./variants.sh $1/store Test_HERO_STORE $S/walk_store.json 28 "g12=cmd:by.VideoMemory 12000"
X=C:/Backyard/build/Home/Windows/Backyard/Binaries/Win64/Backyard.exe; mkdir -p $1/game; date +%X > $1/game/when.txt
timeout 125 "$X" -ByWalk -ByPath=map -BySpeed=run -ByOut=$1/game -RenderOffscreen -windowed -ForceRes -nosound -unattended -ResX=2560 -ResY=1440 "-ExecCmds=r.VSync 0,t.MaxFPS 0,by.VideoMemory 16000" -abslog=$1/game/game.log; echo "game exit $?"; date +%X >> $1/game/when.txt
grep -hE "BYLOAD|frame ms|gpu ms|video memory:|spike|heaviest" $1/game/game.log | sed -E 's/^.*Display: //'
