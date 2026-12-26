#!/bin/bash
# one real bake with the changed exporter before it goes to everybody
cd "$HOME/demos/backyard-pov/unreal/tools"; export ATLAS=4096
MAXS=900 ./bl.sh ../../scene/backyard-pov-scene/publish/SHELL.blend ../../world/src/HOUSE/prep.py SHELL > prep_SHELL.log 2>&1; grep "Error\|Traceback\|saved\|P mend" prep_SHELL.log
MAXS=1800 ./bl.sh ../../world/blend/SHELL.blend export_area_uvturn_test.py SHELL "$(cygpath -m $HOME/demos/backyard-pov/unreal/export)" > run_SHELL.log 2>&1; grep -E "turned|joined|DONE|Error|Traceback|overlap" run_SHELL.log
python ../../world/src/HOUSE/aniso.py SHELL
