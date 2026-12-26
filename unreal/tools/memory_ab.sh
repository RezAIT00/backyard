#!/bin/bash
# memory_ab.sh OUTFOLDER    GAME: 12 GB against 16 GB of video memory in turns, HOME twice and STORE once. Start: python q.py quiet --max 360 -- "C:/Program Files/Git/bin/bash.exe" memory_ab.sh OUT
cd "$HOME/demos/backyard-pov/unreal/tools"; S=C:/Backyard/world/src/MANAGER; export EACH=80
./variants.sh $1/home1 Test_HERO_HOME $S/walk_home.json 16 "g16=cmd:by.VideoMemory 16000" "g12=cmd:by.VideoMemory 12000"
./variants.sh $1/store Test_HERO_STORE $S/walk_store.json 16 "g16=cmd:by.VideoMemory 16000" "g12=cmd:by.VideoMemory 12000"
./variants.sh $1/home2 Test_HERO_HOME $S/walk_home.json 16 "g16=cmd:by.VideoMemory 16000" "g12=cmd:by.VideoMemory 12000"
