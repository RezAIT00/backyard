#!/bin/bash
# test.sh AREA shell "shots" [more areas]  -> test map and pictures in checks/SHOPS/AREA
D="$(cd "$(dirname "$0")" && pwd)"; A=$1; sh=$2; s=$3; shift 3; python "$(cygpath -m $D)/shotgen.py" $A $sh $s; cd "$D/../../../unreal/tools"
[ "$NOMAP" ] || ./main.sh Test_$A $A WORLD TOWN "$@" 2>&1 | grep -E "BY|Error|FAILED" | tail -3 | cut -c1-200
MAP=/Game/Maps/Test_$A ./shots.sh ../../checks/SHOPS/$A/shots.json 1920 1080 2>&1 | grep -vE "^\[q\]" | tail -12; cat ../../checks/SHOPS/$A/report.txt
