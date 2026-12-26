#!/bin/bash
# exe.sh FOLDER [arguments]    starts a finished game (build/FOLDER/Windows/Backyard.exe) through the queue and waits for its end. Only GAME and MANAGER.   exe.sh Trial /Game/Maps/Test_GAME -ByPlay=C:/.../cues.json -RenderOffscreen -ResX=1920 -ResY=1080
export MSYS2_ARG_CONV_EXCL='*'; R=$(cygpath -m "$HOME/demos/backyard-pov"); F=$1; shift; X="$R/build/$F/Windows/Backyard/Binaries/Win64/Backyard.exe"; [ -f "$X" ] || X="$R/build/$F/Windows/Backyard/Binaries/Win64/Backyard-Win64-Shipping.exe"; L="$R/unreal/tools/exe_$F.log"
python "$R/unreal/tools/q.py" ${LANE:-ue} --max ${MAXS:-600} -- "$X" "$@" "-abslog=$L" > "$L.q" 2>&1; echo "exit $?"; cat "$L.q"
grep -E "BY[A-Z]+|Fatal|Error:|Assertion failed" "$L" 2>/dev/null | sed -E 's/^\[[^]]*\]\[ *[0-9]*\]//' | cut -c1-240 | awk '!s[$0]++' | tail -${TAIL:-40}
