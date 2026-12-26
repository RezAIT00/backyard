#!/bin/bash
# spk.sh store|home     one quiet walk with an Unreal Insights trace, then its GPU events as csv and what stood out in the slow frames (GAME's gpuspikes.py). LIGHT
cd "$HOME/demos/backyard-pov"; O=C:/Backyard/checks/LIGHT/spk_$1; U=$(echo $1 | tr a-z A-Z); mkdir -p $O; export MSYS2_ARG_CONV_EXCL='*'
QUIET=1 MAXS=360 SPEED=walk OUT=$O MAP=/Game/Maps/Test_HERO_$U WALKPATH=world/src/MANAGER/walk_$1.json EXTRA="-trace=default -statnamedevents -tracefile=$O/walk.utrace" bash -c "$(cat unreal/tools/walk.sh)" "$PWD/unreal/tools/walk.sh" time 2560 1440
ls -la $O; echo "TimingInsights.ExportTimingEvents $O/ev_gpu.csv -columns=ThreadName,TimerName,StartTime,Duration,Depth -threads=GPU* -timers=*" > $O/export.rsp
python unreal/tools/q.py chk -- "C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealInsights.exe" "-OpenTraceFile=$O/walk.utrace" -NoUI -AutoQuit "-ABSLOG=$O/insights.log" "-ExecOnAnalysisCompleteCmd=@=$O/export.rsp" -Messaging
ls -la $O/ev_gpu.csv && python -P checks/GAME/gpuspikes.py $O 28 20 8
