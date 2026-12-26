#!/bin/bash
# impall.sh AREA...   imports several baked areas in ONE start of Unreal (one wait in the queue). Areas whose files were held open by a running game are done again
cd "$HOME/demos/backyard-pov/unreal/tools"; todo="$*"
for i in 1 2 3 4 5; do L=ue_ue_area_${todo%% *}.log; MAXS=1500 TAIL=40 ./ue.sh ue_area.py $todo; n=""; for a in $todo; do grep -q "BY $a actors" $L || n="$n $a"; grep -q "/$a/.*Error saving\|Error saving.*/$a[/.]\|could not save.*$a" $L && n="$n $a"; done
  todo=$(echo $n | tr ' ' '\n' | sort -u | tr '\n' ' ' | xargs); [ -z "$todo" ] && { echo "all saved"; exit 0; }; echo "again: $todo"; sleep 10; done; echo "NOT DONE $todo"
