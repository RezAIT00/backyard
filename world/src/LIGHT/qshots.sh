#!/bin/bash
# qshots.sh JSON MAP [w h]   (SOFT= in front: also without imports)     a shots json alone on the machine (quiet lane, at most 6 minutes), for the cost per render step: then python prof.py checks/LIGHT/JSON/profile.log CAMERA .25 6. LIGHT
cd "$HOME/demos/backyard-pov"; export MSYS2_ARG_CONV_EXCL='*'; O=C:/Backyard/checks/LIGHT/$1; mkdir -p $O; rm -f $O/profile.log
python unreal/tools/q.py quiet ${SOFT---soft} --max 360 -- "C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" C:/Backyard/unreal/Backyard/Backyard.uproject /Game/Maps/$2 -game -RenderOffscreen -windowed -ResX=${3:-2560} -ResY=${4:-1440} -ForceRes -unattended -nosplash -AssetGatherAll=false -nosound -NoVSync "-ExecCmds=r.VSync 0,t.MaxFPS 0" -ByShots=C:/Backyard/world/src/LIGHT/$1.json -abslog=$O/profile.log > $O/q.txt 2>&1
echo "exit $?"; grep "^\[q\]" $O/q.txt; grep "BYSHOT .*frame" $O/profile.log | sed 's/.*BYSHOT//' | cut -c1-120; python world/src/LIGHT/prof.py $O/profile.log
