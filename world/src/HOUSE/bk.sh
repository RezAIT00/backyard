#!/bin/bash
# bk.sh AREA...   bake + import, one after the other. Waits for free memory first (a 4096 atlas needs about 4 GB, an 8192 one 12), tries again when Blender ran out of it
export ATLAS=${ATLAS:-4096}; cd "$HOME/demos/backyard-pov/unreal/tools"
free() { powershell.exe -NoProfile -c "[int]((Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory/1MB)" | tr -d '\r'; }
for a in "$@"; do ok=0
  for i in 1 2 3 4; do for j in $(seq 40); do [ "$(free)" -ge ${NEED:-9} ] && break; sleep 15; done
    ./bake.sh $a; grep -q "X $a .*DONE" run_$a.log && { ok=1; break; }; echo "$a bake failed, try $i"; sleep 20; done
  [ $ok = 1 ] && { [ -f "../../world/src/$a/post.py" ] && python "../../world/src/$a/post.py"; ../../world/src/HOUSE/imp.sh $a; }
done
