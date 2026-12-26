#!/bin/bash
# imp.sh NAME step + step ..     one import through the queue. "CHAIN ok" is not enough: a file that a running game has open is NOT written (ue.sh says so), then the whole import runs again, at most 5 times
export MSYS2_ARG_CONV_EXCL='*'; cd /c/Backyard/unreal/tools; n=$1; shift
for i in 1 2 3 4 5; do
  o=$(MAXS=2400 ./ue.sh ue_chain.py $n "$@" 2>&1); echo "$o" | grep -E "BY |FAILED|Error|NOT SAVED|could not" | cut -c1-240 | tail -24
  if echo "$o" | grep -q "NOT SAVED"; then echo "-- try $i: held $(date +%H:%M)"; sleep 45; continue; fi
  echo "$o" | grep -q "CHAIN ok" && { echo "ALL SAVED try $i $(date +%H:%M)"; exit 0; }; echo "-- try $i: chain not ok"; exit 1
done; echo "STILL HELD after 5 tries"; exit 1
