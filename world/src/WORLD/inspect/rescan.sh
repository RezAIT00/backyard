#!/bin/bash
# rescan.sh PATCH OLDNAME   after a round of imports: keeps the last scan in checks/WORLD/inspect/OLDNAME, reads all levels of the patch again (Unreal, a minute), scans for float, zfight, poke, holes and low branches, and prints only what is new since the last scan (scandiff.py)
R="$HOME/demos/backyard-pov"; O="$R/checks/WORLD/inspect"; Y="$R/assets/WORLD_py/Scripts/python.exe"; P=$1; N=$2; mkdir -p "$O/$N"
for k in float zfight poke holes; do [ -f "$O/$N/${P}_$k.txt" ] || cp "$O/${P}_$k.txt" "$O/$N/" 2>/dev/null; done
cd "$R/unreal/tools"; ./inspect.sh list $(cat "$R/board/hero/.$P.levels") 2>&1 | grep -E "BY list|Error|FAILED" | tail -n 30 | cut -c1-150
# one after the other: two at the same time need 26 GB and one of them died
for h in "float zfight" "poke holes"; do for k in 1 2 3; do ./inspect.sh $P $h again=1 > "$O/run_${P}_${h%% *}.txt" 2>&1; grep -q MemoryError "$O/run_${P}_${h%% *}.txt" || break; sleep 30; done; done
grep -vE "^\[q\]|note:" "$O/run_${P}_float.txt" "$O/run_${P}_poke.txt" | tail -n 14 | cut -c1-220
[ $P = HOME ] && "$Y" -X utf8 "$R/world/src/WORLD/inspect/hang.py" HOME step=.12 | grep -v note: | cut -c1-160
C:/Python314/python.exe -X utf8 "$R/world/src/WORLD/inspect/scandiff.py" $P "$N" float zfight poke > "$O/diff_$P.txt" 2>&1; wc -l "$O/diff_$P.txt"; head -n 60 "$O/diff_$P.txt" | cut -c1-230
