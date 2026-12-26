#!/bin/bash
# round.sh NAME [w-files...]   waits for a running import of mine, then: import + plantings + Test_LOOP (my area with all neighbours that exist) in one queue turn, then the loop pictures checks/WORLD/w0..w3 side by side
cd "$(dirname "$0")"; C=../../../checks/WORLD; T=../../../unreal/tools; N=$1; shift
while grep -q "." $C/.importing 2>/dev/null; do sleep 5; done
echo 1 > $C/.importing; LV=Test_LOOP AREAS="WORLD FL_WORLD FL_WFIELD FL_JOINT STREET FL_STREET TOWN FL_TOWN CREEK FL_CREEK EXTERIOR FL_FRONT FRONT SHOPSIGNS BOOKS CAFE HARDWARE GROCER" ./go.sh $N a > $C/$N.log 2>&1; r=$?; : > $C/.importing; [ $r != 0 ] && exit 1
c=$(cygpath -m "$PWD/$C"); cd $T; for w in "$@"; do (MAP=/Game/Maps/Test_LOOP ./shots.sh $c/$w.json > $c/$w.log 2>&1; "C:/Python314/python.exe" ../../world/src/WORLD/walk.py sheet $c/$w $c/$w.jpg) & sleep 1; done; wait
