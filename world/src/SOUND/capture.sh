#!/bin/bash
# From unreal/tools, after GAME has built the submix recorder and Test_SOUND exists.
set -eu
export MAP=/Game/Maps/Test_SOUND SPEED=walk
D="$HOME/demos/backyard-pov/checks/SOUND"
export MAXS=300
record(){
  export OUT="$D/$1"
  mkdir -p "$OUT"
  local dest="$D/$1.wav"
  if [ -s "$dest" ] && grep -q 'BYWALK sound ' "$OUT/$2.log";then return;fi
  ./walk.sh "$2" "$dest"
  test -s "$dest" && grep -q 'BYWALK sound ' "$OUT/$2.log" || { echo "No verified master audio in $dest"; exit 1; }
}
case "$1" in
 smoke) export FROM=60 TO=77;record smoke sound;;
 doors) record doors doorsound;;
 loop)
   for a in 0 285 570 855 1140 1425; do
     export FROM=$a TO=$((a+285))
     record "part$a" sound
   done
   python ../../world/src/SOUND/join.py;;
 *) exit 2;;
esac

