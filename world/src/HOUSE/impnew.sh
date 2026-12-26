#!/bin/bash
# impnew.sh     imports every new bake of the house in one start; areas with files held open by a running game are done again. Exit 0 and "all saved" only if everything really went in
cd "$HOME/demos/backyard-pov/unreal/tools"; L=ue_ue_house_new_x.log
for i in 1 2 3 4 5; do MAXS=1500 TAIL=40 ./ue.sh ue_house_new.py x "$@"
  grep -q "BY HOUSE import done" $L || { echo "IMPORT FAILED"; grep -m3 "Error: \w*Error" $L | cut -c1-200; exit 1; }; grep "FAILED" $L | cut -c1-200
  n=0; for a in DOOR SHELL LIVING KITCHEN PROPS EXTERIOR HALL FRONT; do grep -q "Error saving.*/Content/$a/\|Error saving.*/Maps/$a\.\|could not save $a" $L && { echo "locked: $a"; rm -f ../export/.in_$a; n=1; }; done; [ $n = 0 ] && { echo "all saved"; exit 0; }; sleep 10; done; echo "STILL LOCKED"; exit 1
