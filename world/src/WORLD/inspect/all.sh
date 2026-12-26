#!/bin/bash
# all.sh PATCH ... [-- LEVEL ...]   reads the given levels again, then the four checks of every patch; progress in checks/WORLD/inspect/run_PATCH.txt, last line REND.  TEST=1: first the planted faults in STORE (run_test.txt)
cd "$HOME/demos/backyard-pov/unreal/tools"; O=../../checks/WORLD/inspect; P=(); while [ $# -gt 0 ] && [ "$1" != -- ]; do P+=("$1"); shift; done; shift
for p in "${P[@]}"; do : > $O/run_$p.txt; done
[ $# -gt 0 ] && ./inspect.sh list "$@" > $O/run_list.txt 2>&1
[ -n "$TEST" ] && { ./inspect.sh STORE test=1 > $O/run_test.txt 2>&1; echo REND >> $O/run_test.txt; }
for p in "${P[@]}"; do ./inspect.sh $p float zfight poke holes again=1 > $O/run_$p.txt 2>&1; echo REND >> $O/run_$p.txt; done
