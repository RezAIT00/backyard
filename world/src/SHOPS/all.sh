#!/bin/bash
# all.sh [shots.json]    grocer from script to pictures: Blender build, export (again if the bake failed), import, own cameras in Test_HERO_STORE.  all.sh build = only Blender;  all.sh export
cd "$(dirname "$0")/../../../unreal/tools"
if [ "$1" != export ]; then MAXS=900 ./bl.sh - ../../world/src/SHOPS/store.py 2>&1 | grep -v Deprec | grep -E "^BY|Error|line |waited" | cut -c1-500 | tee /tmp/store_build.txt; grep -q "BY saved" /tmp/store_build.txt || exit 1; fi
[ "$1" = build ] && exit
ok=; for i in 1 2 3 4; do ./bake.sh GROCER 2>&1 | tail -4 | cut -c1-300 | tee /tmp/bake_g.txt; grep -q "DONE" /tmp/bake_g.txt && ! grep -q "FAILED\|Error" /tmp/bake_g.txt && ok=1 && break; sleep 20; done; [ $ok ] || { echo "EXPORT FAILED"; exit 1; }
[ "$1" = export ] && exit
./hero.sh STORE "${1:-../../world/src/SHOPS/store_shots.json}" ue_area.py GROCER inc=1 2>&1 | tail -20
