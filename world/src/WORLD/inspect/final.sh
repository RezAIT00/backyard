#!/bin/bash
# final.sh FOLDER TAG [STORE|HOME ...]   films a finished game both ways, one after the other in ONE shell (two at once fill the card), then queues the full check of each. Start in the background from anywhere.
cd "$(dirname "$0")/../../../../unreal/tools"; F=C:/Backyard/checks/WORLD/inspect/film; B=$1; T=$2; shift 2; export LONG=600 MSYS2_ARG_CONV_EXCL='*'; [ $# = 0 ] && set -- STORE HOME
for m in "$@"; do l=$(echo $m | tr A-Z a-z); for d in fwd rev; do n=${T}_${l}_$d; w=$F/${l}_$d.json; [ $m$d = HOMEfwd ] && w=map
C:/Python314/python.exe q.py ue --max 650 -- 'C:/Program Files/Git/bin/bash.exe' ../../world/src/WORLD/inspect/gfilm.sh $B $F/$n.mp4 $w $m 2>&1 | grep -E 'exit|SUMM|DOOR'; grep -E 'gpu ms|video mem' $F/$n/walk.txt; date +%H:%M:%S
(cd ../../world/src/WORLD; unset MSYS2_ARG_CONV_EXCL; bash inspect/viaq.sh "P=9 inspect/filmcheck.sh $n; inspect/blinkall.sh $n" > $F/$n.log 2>&1) &
done; done; wait; echo ALL CHECKED; date +%H:%M:%S
