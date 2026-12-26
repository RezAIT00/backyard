#!/bin/bash
# go.sh [ids]   build + bake + import of STREET + private test map, each step only if the one before worked.  AREAS="..." = other areas in the test map
cd ~/demos/backyard-pov/unreal/tools; /c/Python314/python.exe ../../world/src/STREET/work.py $(printf '%s\n' "$@" | grep -v =) || exit 1; ./bl.sh - ../../world/src/STREET/build.py "$@" > run_STREET_build.log 2>&1; grep -E "^BY|Error|Traceback|line [0-9]" run_STREET_build.log | tail -25; grep -q "^BY saved" run_STREET_build.log || exit 1
ATLAS=4096 ./bake.sh STREET; grep -q DONE run_STREET.log || exit 1; [ -n "$NOIMP" ] && exit 0
MAXS=2400 ./ue.sh ue_chain.py STREET ue_area.py STREET inc=1 + ue_main.py Test_STREET STREET ${AREAS:-WORLD EXTERIOR YARD LAWN FL_WORLD FL_STREET FL_FRONT} | grep -v "copies collide" | tail -12
