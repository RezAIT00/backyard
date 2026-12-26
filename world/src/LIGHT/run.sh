#!/bin/bash
# run.sh JSON MAP [w h]    my film/loop shots. Pictures older than this start are removed AFTER the run (a failed run can never be mistaken for a new one, and the old ones stay readable while it queues), then the comparison sheet
cd "$HOME/demos/backyard-pov/unreal/tools"; J=../../world/src/LIGHT/$1.json; O=$(python -c "import json,sys;print(json.load(open(sys.argv[1]))['out'])" $J); mkdir -p "$O"; M=$(mktemp)
MAP=/Game/Maps/$2 ./shots.sh $J ${3:-1920} ${4:-1080}
for n in $(python -c "import json,sys;print(*[s['name'] for s in json.load(open(sys.argv[1]))['shots']])" $J); do [ "$O/$n.png" -nt "$M" ] || { echo "MISSING $n"; rm -f "$O/$n.png"; }; done; rm -f $M
case $1 in film*) python ../../world/src/LIGHT/cmp.py "$O";; esac
