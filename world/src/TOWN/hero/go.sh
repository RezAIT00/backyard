#!/bin/bash
# go.sh      builds the STORE patch and bakes it (world/blend/HS_TOWN.blend -> unreal/export/HS_TOWN). Stops when the build did not finish. go.sh build = only the build; bake.sh = only the bake.
cd "$HOME/demos/backyard-pov/unreal/tools"; L=run_HS_TOWN_build.log
./bl.sh - ../../world/src/TOWN/hero/store.py grocer dime cobbler walk lot > $L 2>&1; grep -E "^T |BOARD|Error|Traceback|NO MODEL" $L | cut -c1-200; grep -q "T saved HS_TOWN" $L || { echo "BUILD FAILED"; tail -15 $L | cut -c1-300; exit 1; }
[ "$1" = build ] && exit 0
exec ../../world/src/TOWN/hero/bake.sh
