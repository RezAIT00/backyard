#!/bin/bash
# bb.sh AREA...   HALL and FRONT: runs the build script (log world/src/AREA/build_run.log), then bakes. Stops at a failed build. No import (impnew.sh does that)
cd "$HOME/demos/backyard-pov/unreal/tools"
for a in "$@"; do MAXS=900 ./bl.sh - ../../world/src/$a/build.py > ../../world/src/$a/build_run.log 2>&1; grep -q "Traceback\|Error:" ../../world/src/$a/build_run.log && { echo "$a BUILD FAILED"; grep -A3 "Traceback\|Error:" ../../world/src/$a/build_run.log | tail -5; continue; }; echo "$a built"; ../../world/src/HOUSE/bko.sh $a; done; echo "BB END"
