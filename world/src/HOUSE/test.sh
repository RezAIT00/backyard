#!/bin/bash
# test.sh [map] [film = film rooms and hall] [front] [walk] [doors] [time]     my test map and, side by side, the parts named. No names = all
cd "$HOME/demos/backyard-pov/unreal/tools"; H=../../world/src/HOUSE; W="${*:-map film front walk doors}"; export MAP=${MAP:-/Game/Maps/Test_HERO_HOME}
has() { [[ " $W " == *" $1 "* ]]; }
has map && { ./hero.sh HOME - | cut -c1-220; }      # the shared HOME map, goes first in the queue
has film && ./shots.sh $H/film.json 2>&1 | grep -E "BYSHOT|exit|Fatal" | tail -4 &
has front && ./shots.sh $H/front.json 2>&1 | grep -E "BYSHOT|exit|Fatal" | tail -4 &
has walk && { for w in walk_in walk_out; do OUT=$HOME/demos/backyard-pov/checks/HOUSE/$w WALKPATH=$H/$w.json ./walk.sh check > ../../checks/HOUSE/$w.txt 2>&1; done; echo "walk done"; } &
has doors && { ./walk.sh doors > ../../checks/HOUSE/doors.txt 2>&1; echo "doors done"; } &
has time && { WALKPATH=$H/walk_in.json ./walk.sh time 1920 1080 > ../../checks/HOUSE/time_in.txt 2>&1; echo "time done"; } &
wait; echo "test finished $(date +%H:%M)"
