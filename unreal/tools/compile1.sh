#!/bin/bash
# compile1.sh ByShots ByServe ...   checks single files for the editor (the parts inside #if WITH_EDITOR). Goes through the queue only for its memory. Only GAME
export MSYS2_ARG_CONV_EXCL='*'; P=$(cygpath -w "$HOME/demos/backyard-pov/unreal/Backyard")
for f in "$@"; do F="$P/Source/Backyard/$f.cpp"; python "$(cygpath -m "$HOME/demos/backyard-pov/unreal/tools/q.py")" cc --max 900 -- cmd.exe /c "C:/PROGRA~1/EPICGA~1/UE_5.8/Engine/Build/BatchFiles/Build.bat" BackyardEditor Win64 Development "-Project=$P/Backyard.uproject" "-SingleFile=$F" -NoEngineChanges -WaitMutex -MaxParallelActions=5 2>&1 | grep -E "error|Result|fatal" | sort -u | head -12 | cut -c1-300; done
