#!/bin/bash
# film.sh AREA...   film publish file -> prep -> bake (4096 atlases, waits for memory, tries again) -> Unreal
cd "$HOME/demos/backyard-pov/unreal/tools"; for a in "$@"; do MAXS=900 ./bl.sh ../../scene/backyard-pov-scene/publish/$a.blend ../../world/src/HOUSE/prep.py $a 2>&1 | grep "^P \|Error\|Traceback"; ../../world/src/HOUSE/bk.sh $a; done
