#!/bin/bash
# imp.sh AREA...   ue_area.py, and again (up to 6 times) for the areas whose files another agent's running game held open ("Error saving")
cd "$HOME/demos/backyard-pov/unreal/tools"; todo="$*"
for i in 1 2 3 4 5 6; do n=""; for a in $todo; do ./ue.sh ue_area.py $a | tail -2; grep -q "Error saving\|could not save" ue_ue_area_$a.log && { echo "locked: $a"; n="$n $a"; }; done; todo="$n"; [ -z "$todo" ] && { echo "all saved"; exit 0; }; sleep 15; done; echo "STILL LOCKED $todo"
