#!/bin/bash
# chain.sh   one full round of the grocer: build, export, import until every mesh is saved, list for the inspector, pictures of proof7.json -> checks/SHOPS/ue7, and the inspection float zfight poke holes -> /tmp/insp.txt.   Start: bash world/src/SHOPS/chain.sh > /tmp/chain.txt 2>&1
cd C:/Backyard/world/src/SHOPS
if [ "$1" != go ]; then      # chain.sh go = the build is there and looked at, go on with the export
./all.sh build || { echo "BUILD FAILED"; exit 1; }
grep -q 'BY saved' /tmp/store_build.txt || { echo "BUILD FAILED"; exit 1; }
fi; [ "$1" = build ] && exit 0
./all.sh export
grep -q 'EXPORT FAILED' /tmp/chain.txt /tmp/chain2.txt 2>/dev/null && { echo "STOPPED"; exit 1; }
cd ../../../unreal/tools
for i in 1 2 3; do ./hero.sh STORE - ue_area.py GROCER inc=1 > /tmp/imp_u.txt 2>&1; tail -6 /tmp/imp_u.txt; grep -q 'CHAIN ok' /tmp/imp_u.txt && ! grep -qE 'could not save|NOT SAVED|CHAIN FAILED' /tmp/imp_u.txt && ok=1 && break; echo "import again"; sleep 45; done
[ $ok ] || echo "IMPORT NOT CLEAN"
./inspect.sh list GROCER SIGNS 2>&1 | tail -2
( ./inspect.sh STORE float zfight poke holes > /tmp/insp.txt 2>&1; grep -qE 'MemoryError|Traceback' /tmp/insp.txt && { sleep 60; ./inspect.sh STORE float zfight poke holes > /tmp/insp.txt 2>&1; } ) &      # once more when the computer had no memory left
./hero.sh STORE ../../world/src/SHOPS/${P:-proof7.json} 2>&1 | tail -4
wait; tail -2 /tmp/insp.txt
