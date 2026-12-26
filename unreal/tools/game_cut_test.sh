#!/bin/bash
# game_cut_test.sh starts|changes|pics|compare   GAME: does the cut game (build/Cut) do what build/Both does? starts: 6 + 6 with sound. changes: 4 in one game. pics: the acceptance pictures of both games; compare: picture against picture, and Both against its own older run = how much two runs differ anyway
export MSYS2_ARG_CONV_EXCL='*'; cd C:/Backyard/unreal/tools; R=C:/Backyard; O=$R/checks/GAME/cut; mkdir -p $O; SH="C:/Program Files/Git/bin/bash.exe"; G=$R/world/src/GAME
q() { python -P owner_plays.py || exit 9; python -P q.py quiet --soft --max 350 -- "$SH" "$@"; }
python -P owner_plays.py guard & W=$!; trap "kill $W 2>/dev/null" EXIT
case $1 in
 starts) SOUND= LIMIT=345 q game_starts.sh Cut 6; START=STORE SOUND= LIMIT=345 q game_starts.sh Cut 6;;
 changes) python -P $G/long.py 4; SND= q game_long.sh Cut; python -P $G/long.py read; mkdir -p $O/changes; cp $R/checks/GAME/long/*_here.png $O/changes/;;
 pics) for b in Both Cut; do for p in HOME STORE; do q game_accept.sh $b $p; done; for j in both_exe both_set1 both_set2 ends_HOME ends_STORE shopdoors_exe; do o=$(python -P -c "import json;print(json.load(open('$G/$j.json'))['out'])"); mkdir -p $O/$b/$j; cp "$o"/*.png $O/$b/$j/; done; done;;
esac
