#!/bin/bash
# regen.sh [quick]   whole geometry chain without Unreal: geo -> props + far (side by side) -> merge. Tries geo again when the machine is short of memory. Log checks/WORLD/regen.log, last line "REGEN ok" or "REGEN failed"
cd "$(dirname "$0")"; P="C:/Python314/python.exe"; L=../../../checks/WORLD; : > $L/regen.log
for i in 1 2 3; do "$P" geo.py $1 > $L/geo.log 2>&1 && break; tail -n 1 $L/geo.log >> $L/regen.log; [ $i = 3 ] && { echo "REGEN failed geo" >> $L/regen.log; exit 1; }; sleep 20; done
"$P" props.py > $L/props.log 2>&1 & a=$!; "$P" far.py > $L/far.log 2>&1 & b=$!; "$P" pave.py > $L/pave.log 2>&1 & c=$!; wait $a || f=props; wait $b || f=far; wait $c || f=pave; [ -n "$f" ] && { echo "REGEN failed $f" >> $L/regen.log; exit 1; }
"$P" merge.py > $L/merge.log 2>&1 || { echo "REGEN failed merge" >> $L/regen.log; exit 1; }
for f in geo props far pave merge; do tail -n 1 $L/$f.log | cut -c1-250; done >> $L/regen.log; echo "REGEN ok" >> $L/regen.log
