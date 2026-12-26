#!/bin/bash
# shots.sh shots.json [w h]   runs the game off screen through the machine queue, saves a PNG per camera and report.txt (frame and GPU time) into the json's "out". MAP=/Game/Maps/NAME (default Main), CMDS="r.X 1,r.Y 2" extra console commands, EXTRA="-x=1" extra command line
export MSYS2_ARG_CONV_EXCL='*'; E=$(cygpath -m "/c/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe"); T="$HOME/demos/backyard-pov/unreal/tools"; L="$T/shots_$(basename $1 .json).log"
Z="r.VSync 0,t.MaxFPS 0,${CMDS:-stat none}"
# normally a game that is already open takes the pictures (serve.py): under a minute instead of a new start. OWN=1 or EXTRA=... starts a game of its own
# QUIET=soft (graphics card free) or QUIET=1 (whole machine free, at most 6 minutes): only for measurements, a game of its own
QL=ue; [ -n "$QUIET" ] && OWN=1 && QL=quiet; [ "$QUIET" = soft ] && QL="quiet --soft"
if [ -z "$OWN$EXTRA" ]; then python "$(cygpath -m $T)/serve.py" ask "$(cygpath -am $1)" ${2:-1920} ${3:-1080} ${MAP:-/Game/Maps/Main} "$Z" "$(cygpath -am $L)" > "$L.q" 2>&1
else python "$(cygpath -m $T)/q.py" $QL --max ${MAXS:-900} -- "$E" "$(cygpath -m $HOME/demos/backyard-pov/unreal/Backyard/Backyard.uproject)" ${MAP:-/Game/Maps/Main} -game -RenderOffscreen -windowed -ResX=${2:-1920} -ResY=${3:-1080} -ForceRes -unattended -nosplash -AssetGatherAll=false -nosound -NoVSync $EXTRA "-ExecCmds=$Z" "-ByShots=$(cygpath -am $1)" "-abslog=$(cygpath -am $L)" > "$L.q" 2>&1; fi; echo "exit $?"; cat "$L.q"; grep -E "BYSHOT|BYSERVE|Fatal|Error:|Assertion failed|^\[q\]" "$L" | sed -E 's/^\[[^]]*\]\[ *[0-9]*\]//' | cut -c1-240 | tail -${TAIL:-25}
