#!/bin/bash
# game_all.sh FOLDER [parts]    GAME: everything a finished HOME+STORE game must pass, part after part, each in its own quiet moment (only the graphics card, imports go on). parts (default all): walks changes accept starts on. Results: checks/GAME/all/PART.txt, one line per part in checks/GAME/all/log.txt
SOFT=${SOFT---soft}; export MSYS2_ARG_CONV_EXCL="*"; cd C:/Backyard/unreal/tools; B=$1; shift; PARTS=${*:-walks changes accept starts on}; C=C:/Backyard/checks/GAME; O=$C/all; G=C:/Backyard/world/src/GAME; mkdir -p $O; SH="C:/Program Files/Git/bin/bash.exe"
q() { local n=$1; shift; python q.py quiet $SOFT --max 360 -- "$SH" -c "$*" > $O/$n.txt 2>&1; echo "$(date +%H:%M:%S) $n: exit $?" | tee -a $O/log.txt; }
for p in $PARTS; do case $p in
 walks) q walk_home "ADD='t.MaxFPS 0;r.VSync 0' ./game_walk.sh $B $C/all/walk_home; START=STORE ADD='t.MaxFPS 0;r.VSync 0' ./game_walk.sh $B $C/all/walk_store";;
 changes) rm -f $C/changes/*.png; q changes "./game_play.sh $B $G/chg_00.json 2560 1440"; python -P $G/changes.py read | tee -a $O/log.txt;;
 accept) q accept_home "./game_accept.sh $B HOME"; q accept_store "./game_accept.sh $B STORE";;
 on) rm -f $C/two/*/*.png; q on "./game_play.sh $B $G/on_a.json 1280 720";;
 starts) for i in 1 2 3; do q starts_home_$i "LIMIT=350 ./game_starts.sh $B 8"; q starts_store_$i "START=STORE LIMIT=350 ./game_starts.sh $B 8"; done; grep -h "starts good" $O/starts_*.txt | tee -a $O/log.txt;;
esac; done
