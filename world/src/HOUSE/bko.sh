#!/bin/bash
# bko.sh AREA...   bake only (like bk.sh, without the import), one after the other. film=1 in front: runs prep.py first
export ATLAS=${ATLAS:-4096}; cd "$HOME/demos/backyard-pov/unreal/tools"
free() { powershell.exe -NoProfile -c "[int]((Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory/1MB)" | tr -d '\r'; }
for a in "$@"; do
  [ -n "$film" ] && MAXS=900 ./bl.sh ../../scene/backyard-pov-scene/publish/$a.blend ../../world/src/HOUSE/prep.py $a 2>&1 | grep "Error\|Traceback\|saved" | tee prep_$a.log; [ -n "$film" ] && ! grep -q saved prep_$a.log && { echo "$a PREP FAILED, not baked"; continue; }
  for i in 1 2 3 4; do for j in $(seq 40); do [ "$(free)" -ge ${NEED:-9} ] && break; sleep 10; done
    TAIL=1 ./bake.sh $a; grep -q "X $a .*DONE" run_$a.log && { python "$HOME/demos/backyard-pov/world/src/HOUSE/fillgaps.py" $a; break; }; echo "$a bake failed, try $i"; sleep 10; done
done
