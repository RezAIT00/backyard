#!/bin/bash
# imp.sh PACK:NAME ...  [+ more steps]     import meshes; what "could not save" (a running game had the file open) is imported again alone, up to 8 times. Then the steps after the + (ue_flora.py ...). NAME may have a *
cd ~/demos/backyard-pov/unreal/tools; export MAXS=${MAXS:-1500}; set -f; A=(); while [ $# -gt 0 ] && [ "$1" != + ]; do A+=("$1"); shift; done; shift; L=/tmp/fl_imp_$$.txt; T=("${A[@]}")
for i in 1 2 3 4 5 6 7 8; do
 ./hero.sh HOME - ue_flora.py mesh "${T[@]}" > $L 2>&1; G=ue_ue_chain_Test_HERO_HOME_$(echo "ue_flora.py mesh ${T[*]}" | tr -c 'A-Za-z0-9\n' _ | cut -c1-24).log; B=$(grep -aoE "could not save [A-Za-z0-9_]+" $G | awk '{print $4}' | sort -u | tr '\n' ' '); echo "$(date +%H:%M) try $i: not saved: ${B:-nothing}"; grep -E "FAILED|IMPORT" $L | cut -c1-200
 [ -z "$B" ] && break; N=(); for b in $B; do for a in "${A[@]}"; do p=${a%%:*}; w=${a#*:}; case $b in ${w:-*}) N+=("$p:$b"); break;; esac; done; done; T=("${N[@]}"); [ ${#T[@]} = 0 ] && break; sleep 15
done
[ $# -gt 0 ] && for i in 1 2 3 4 5; do ./hero.sh HOME - "$@" > $L 2>&1; cut -c1-220 $L; grep -qi "could not save\|NOT SAVED\|FAILED" $L || break; sleep 20; done; echo IMP DONE
