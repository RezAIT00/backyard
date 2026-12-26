#!/bin/bash
# walk.sh check|time|video|doors|keys  [args]     the walking robot. MAP=/Game/Maps/NAME (default Main). FROM=0 TO=9999 metres along plan.LOOP, SPEED=run|walk, WALKPATH=my.json {"path":[[x,y,z],..]} instead of the loop, WALKPATH=map = the walk of a map that is only a piece (world/game/MAPNAME.json, make_patch.py)
#   walk.sh check              walks it with real physics and no picture, about 5 x faster than life. Lists holes, gaps, steps, falls, stuck places
#   walk.sh time [w h]         renders in real time without a window, default 2560 x 1440: frame times, spikes, heaviest stretches
#   walk.sh video out.mp4 [w h]   1080p60 film of the walk, SPEED=walk by default
#   AT="7.3|command;command" console commands at that second.  EXTRA=-ByTex  once a second video memory and how sharp the textures are
#   walk.sh sound out.wav     the finished sound of the same walk, without a picture. Computed frame by frame in game time (-DeterministicAudio), so a busy machine can not drop or shift anything. walk.sh doorsound out.wav: the same for the doors
#   walk.sh film out.mp4 [w h]    video and sound in one file, from ONE run (video + ANYNAME.wav next to it)
#   walk.sh doors              through every door of world/doors from both sides
#   QUIET=1 walk.sh time ...   alone on the machine, at most 6 minutes: everybody else waits, only for measurements
#   QUIET=soft walk.sh time ...   only the graphics card is free, imports go on: comes much sooner, good for an upper limit
#   walk.sh keys cues.json [w h]  presses keys and takes pictures (menus)
#   NUL=1 walk.sh keys cues.json  the same without any picture: a robot for getting stuck and falling, in the cheap lane

export MSYS2_ARG_CONV_EXCL='*'; R="$HOME/demos/backyard-pov"; E=$(cygpath -m "/c/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe"); T="$R/unreal/tools"; M=${MAP:-/Game/Maps/Main}; mode=${1:-check}; shift; N=$(basename $M); O=$(cygpath -m "${OUT:-$R/unreal/Backyard/Saved/ByWalk/$N}"); mkdir -p "$O"; L="$O/$mode.log"; P=(); [ -n "$WALKPATH" ] && P=("-ByPath=$(cygpath -am $WALKPATH)"); [ "$WALKPATH" = map ] && P=("-ByPath=map")
W="-ByFrom=${FROM:-0} -ByTo=${TO:-99999} -ByOut=$O"; REND="-RenderOffscreen -windowed -ForceRes -nosound -NoVSync"
Q=ue; case $mode in check|doors|look|sound|doorsound) Q=nul;; esac; [ -n "$NUL" ] && [ "$mode" = keys ] && Q=nul && EXTRA="-nullrhi $EXTRA"; [ -n "$QUIET" ] && Q=quiet; [ "$QUIET" = soft ] && Q="quiet --soft"
case $mode in
 check) A="-ByWalk -ByFast -nullrhi -nosound -BySpeed=${SPEED:-run} $W";;
 doors) A="-ByDoors -nullrhi -nosound -ByOut=$O";;
 look)  A="-ByTestLook -nullrhi -nosound";;
 time)  A="-ByWalk -BySpeed=${SPEED:-run} $W $REND -ResX=${1:-2560} -ResY=${2:-1440}"; X="-ExecCmds=r.VSync 0,t.MaxFPS 0,${CMDS:-stat none}";;
 video) V=$(cygpath -am "$1"); A="-ByWalk -BySpeed=${SPEED:-walk} $W -ByVideo=$V -ByFfmpeg=$(cygpath -m "$(which ffmpeg)") $REND -ResX=${2:-1920} -ResY=${3:-1080}"; X="-ExecCmds=${CMDS:-stat none}";;
 film)  FV=$(cygpath -am "$1"); V="${FV%.mp4}_v.mp4"; WV="${FV%.mp4}.wav"; rm -f "$V" "$WV"; A="-ByWalk -BySpeed=${SPEED:-walk} $W -ByVideo=$V -ByWav=$WV -DeterministicAudio -ByFfmpeg=$(cygpath -m "$(which ffmpeg)") ${REND/-nosound /} -ResX=${2:-1920} -ResY=${3:-1080}"; X="-ExecCmds=${CMDS:-stat none}";;
 sound) A="-ByWalk -BySpeed=${SPEED:-walk} $W -ByWav=$(cygpath -am "$1") -nullrhi -DeterministicAudio"; X="-ExecCmds=${CMDS:-stat none}";;
 doorsound) A="-ByDoors -ByOut=$O -ByWav=$(cygpath -am "$1") -nullrhi -DeterministicAudio";;
 keys)  A="-ByPlay=$(cygpath -am "$1") $REND -ResX=${2:-1920} -ResY=${3:-1080}"; X="-ExecCmds=${CMDS:-stat none}";;
esac
RUN=(python "$(cygpath -m $T)/q.py" $Q --max ${MAXS:-900} --); [ -n "$BY_INSIDE" ] && RUN=(timeout ${MAXS:-170}); "${RUN[@]}" "$E" "$(cygpath -m $R/unreal/Backyard/Backyard.uproject)" $M -game -unattended -nosplash -AssetGatherAll=false $A "${P[@]}" ${X:+"$X"} ${AT:+"-ByAt=$AT"} "-abslog=$L" $EXTRA > "$L.q" 2>&1; echo "exit $?"; cat "$L.q"
[ $mode = film ] && if [ -s "$V" ] && [ -s "$WV" ]; then ffmpeg -y -loglevel error -i "$V" -i "$WV" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "$FV" && rm "$V"; else echo "film: picture or sound is missing"; fi
X=$(grep -cE "no object '" "$L"); [ "$X" -gt 0 ] && echo "$X objects of world/*.json are not in this level: grep \"no object\" $L"
grep -E "BYWALK|BYTEX|BYAT|BYDOOR|BYTHING|BYLOOK|BYPLAY|BYLOAD|BYWORLD|BYSTEP|BYDATA|BYLIFE|Fatal|LogByGame: Error|Assertion failed" "$L" | grep -v "no object '" | sed -E 's/^\[[^]]*\]\[ *[0-9]*\]//; s/LogByGame: (Display: |Warning: )?//' | cut -c1-260 | awk '!s[$0]++' | awk -v m=${LINES_MAX:-70} '{a[NR]=$0} END{for(i=1;i<=NR;i++){if(NR>m&&i==m-12)print "... " NR-m " more lines in the log"; if(NR<=m||i<m-12||i>NR-12)print a[i]}}'
