#!/bin/bash
# look.sh NAME [w h]    pictures of shots_NAME.json in the private test map. MK=1 rebuilds the map first
cd ~/demos/backyard-pov/unreal/tools; [ -n "$MK" ] && ./main.sh Test_STREET STREET ${AREAS:-WORLD} | tail -3; MAP=${MAP:-/Game/Maps/Test_STREET} ./shots.sh ../../world/src/STREET/shots_$1.json ${2:-1600} ${3:-900} | tail -4; ls ../../checks/STREET/$1; cat ../../checks/STREET/$1/report.txt 2>/dev/null | cut -c1-200
