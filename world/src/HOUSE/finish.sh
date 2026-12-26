#!/bin/bash
# finish.sh AREA...    waits until the bakes of these areas are finished, imports everything new, takes all my pictures and runs the tests
cd "$HOME/demos/backyard-pov/unreal/tools"; H=../../world/src/HOUSE
fresh() { for a in "$@"; do [ -f ../export/$a.json ] && grep -q "X $a .*DONE" run_$a.log && [ ../export/$a.json -nt ../../world/blend/$a.blend ] || return 1; done; }
for i in $(seq 240); do fresh "$@" && break; sleep 5; done; fresh "$@" && echo "bakes ready $(date +%H:%M)" || { echo "NOT ALL BAKED"; exit 1; }
../../world/src/HOUSE/impnew.sh | tail -5; export MAP=/Game/Maps/Test_HERO_HOME
for l in film front; do ./shots.sh $H/$l.json 2>&1 | grep -E "exit|Fatal|NOT|waits|FAILED" | tail -3 | cut -c1-170; echo "$l pictures $(date +%H:%M:%S)"; done
$H/test.sh walk doors time
