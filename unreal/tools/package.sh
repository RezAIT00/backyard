#!/bin/bash
# package.sh [Development|Shipping] [cook|nocook|copy]   (MAP= and NAME= for a part of the world; several maps with + between them, the game starts with the first)   the Windows game: ROOT/build/Backyard-CONFIG/Windows/Backyard.exe. Log: unreal/tools/package.log. Only GAME and MANAGER run this
#   (cook = the copy is there already, only pack it)
#   It packs a COPY of the project (build/_src/Backyard): nobody's import is disturbed by files the cook holds open, and nobody's half finished import gets into the game. copy = only make the copy and compile it
export MSYS2_ARG_CONV_EXCL='*'; R=$(cygpath -m "$HOME/demos/backyard-pov"); C=${1:-Development}; MAPS=${MAP:-/Game/Maps/Main}; LIVE="$R/unreal/Backyard"; P="$R/build/_src/Backyard"; OUT="$R/build/${NAME:-Backyard-$C}"; B="$P/Content/By"; W="$R/world"; Q="$R/unreal/tools/q.py"; LOG="$R/unreal/tools/package.log"
UAT=$(cygpath -d "/c/Program Files/Epic Games/UE_5.8/Engine/Build/BatchFiles/RunUAT.bat"); EDC=$(cygpath -m "/c/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"); BB="C:\\Program Files\\Epic Games\\UE_5.8\\Engine\\Build\\BatchFiles\\Build.bat"
g=$(df -BG --output=avail /c | tail -1 | tr -dc 0-9); [ "$2" != copy ] && [ "$g" -lt 48 ] && { echo "only $g GB free, packing needs 48 (25 Dec 21:32: the disk ran full)"; exit 1; }
if [ "$2" != nocook ] && [ "$2" != cook ]; then
 mkdir -p "$P/Binaries"; for d in Config Content Source Build Binaries/Win64; do [ -d "$LIVE/$d" ] && { X=(); [ $d = Binaries/Win64 ] && X=(/XD old /XF "*.pdb" "Backyard.*"); [ $d = Content ] && X=(/XD By); robocopy "$(cygpath -w "$LIVE/$d")" "$(cygpath -w "$P/$d")" /MIR /MT:8 /R:20 /W:3 /NFL /NDL /NJH /NP "${X[@]}" > "$LOG.copy" 2>&1; e=$?; [ $e -ge 8 ] && { echo "copy of $d failed ($e)"; tail -5 "$LOG.copy"; exit 1; }; }; done; cp "$LIVE/Backyard.uproject" "$P/"
 rm -rf "$B"; for d in doors interact surfaces sound game life; do mkdir -p "$B/$d"; cp "$W/$d"/*.json "$B/$d/" 2>/dev/null; done; cp "$W/game/map.png" "$B/game/"; rm -f "$B"/*/KIT.json
 # cooked files as files of the copy, not in the cache server that also holds the owner's other projects
 sed -i 's/^UsePakFile=True/UsePakFile=True\nbUseZenStore=False/' "$P/Config/DefaultGame.ini"
 # a trial starts with its own map
 if [ -n "$NAME" ]; then sed -i "s#^GameDefaultMap=.*#GameDefaultMap=${MAPS%%+*}#; s#^EditorStartupMap=.*#EditorStartupMap=${MAPS%%+*}#" "$P/Config/DefaultEngine.ini"; fi
 grep -E "bUseZenStore" "$P/Config/DefaultGame.ini"; grep -E "^GameDefaultMap" "$P/Config/DefaultEngine.ini"
fi
if [ "$2" = copy ]; then python "$Q" cc --max 1200 -- cmd.exe /c "$BB" Backyard Win64 $C "-Project=$(cygpath -w "$P/Backyard.uproject")" -WaitMutex -MaxParallelActions=5 2>&1 | grep -E "error|Result|fatal|Total exec" | sort -u | cut -c1-300 | head; exit; fi
COOK="-cook"; [ "$2" = nocook ] && COOK="-skipcook"
python "$Q" ue --max 7000 -- cmd /c "$UAT" BuildCookRun "-project=$P/Backyard.uproject" -noP4 -utf8output -unattended -platform=Win64 -clientconfig=$C -target=Backyard -build -nocompileeditor $COOK "-map=$MAPS" ${NAME:+-AdditionalCookerOptions=-NoDefaultMaps} -stage -pak -iostore -compressed -package -prereqs -nodebuginfo "-stagingdirectory=$OUT" "-unrealexe=$EDC" > "$LOG" 2>&1; echo "exit $?"
grep -E "BUILD (SUCC|FAIL)|error|Error:|ERROR|Cook: .*(fail|Fail)|AutomationTool exiting|^\[q\]" "$LOG" | cut -c1-240 | tail -${TAIL:-25}
grep -q "BUILD SUCCESSFUL" "$LOG" && rm -rf "$P/Saved" "$P/Intermediate/Build/Win64/x64/Backyard"      # 18 GB that nobody needs any more
[ -d "$OUT/Windows" ] && { T="$W/game/How to walk $(basename "${MAPS%%+*}").txt"; [ "$MAPS" != "${MAPS%%+*}" ] && T="$W/game/How to walk both.txt"; [ -f "$T" ] || T="$W/game/How to walk.txt"; cp "$T" "$OUT/Windows/How to walk.txt"; }; [ -d "$OUT" ] && { du -sh "$OUT"; find "$OUT" -name "*.exe" -size +100k; }
