#!/bin/bash
# round.sh   import what changed, once more when a file was in use, then all pictures of both patches (HOME, close-ups, STORE, pit)
cd ~/demos/backyard-pov/unreal/tools; export MAXS=2400; F=ue_flora.py
STEPS=${STEPS:-"$F mesh sprays:S_maple* sprays:S_plum* sprays:S_linden* + $F mesh small:H_hedge* + $F mesh small:H_beech* small:W_hayfern* + $F trees T_maple_hero T_plum_tall T_linden_hero T_maple_a T_maple_b T_plum_a T_young_a T_linden_a + $F plant FL_STREET + $F plant FL_HERO_HOME"}
set -f
for i in 1 2 3; do ./hero.sh HOME - $STEPS > /tmp/fl_round.txt 2>&1; cut -c1-200 /tmp/fl_round.txt; grep -qi "could not save\|NOT SAVED\|FAILED" /tmp/fl_round.txt || break; echo "== again"; sleep 20; done
set +f
[ -n "$NOPIC" ] && exit
./hero.sh HOME std; MAP=/Game/Maps/Test_HERO_HOME ./shots.sh ../../world/src/FLORA/job_h1.json | grep -E "BYSHOT|Error" | cut -c1-150
./hero.sh STORE std; MAP=/Game/Maps/Test_HERO_STORE ./shots.sh ../../world/src/FLORA/job_pit_ue.json | grep -E "BYSHOT|Error" | cut -c1-150
echo ROUND DONE
