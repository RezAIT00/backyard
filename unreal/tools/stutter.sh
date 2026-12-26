#!/bin/bash
# stutter.sh   GAME: two walks in one quiet window, plain and with a trace. Start:  python q.py quiet --max 360 -- "C:/Program Files/Git/bin/bash.exe" stutter.sh MAP walk.json OUTFOLDER
cd "$HOME/demos/backyard-pov/unreal/tools"; export MSYS2_ARG_CONV_EXCL='*' MAP=/Game/Maps/$1 WALKPATH=$2 SPEED=walk; O=$3; mkdir -p $O/plain $O/trace; date +%T; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader
D="-DDC=(ProjectPak,InstalledProjectPak,EnginePak=InstalledEnginePak,EnterprisePak,ZenLocal)"
export "OUT=$O/plain"; EXTRA="-ByTex $D" ./walk.sh time 2560 1440 > $O/plain.txt 2>&1; date +%T
export "OUT=$O/trace"; EXTRA="-ByTex $D -trace=default,rendercommands,rhicommands,task,file,loadtime -statnamedevents -tracefile=$(cygpath -am $O/walk.utrace)" ./walk.sh time 2560 1440 > $O/trace.txt 2>&1; date +%T
grep -hE "frame ms|gpu ms|video memory|exit" $O/plain.txt $O/trace.txt
