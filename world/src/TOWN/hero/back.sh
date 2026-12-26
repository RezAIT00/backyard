#!/bin/bash
# back.sh check    looks whether the way back is free, changes nothing
# back.sh          puts the last good state back (work/TOWN_good_1822: TOWN and HS_B1 as imported 25 Dec 18:22). HS_B2..B5 go out of the store: level, doors, lights move to work/TOWN_out_<time>, nothing is deleted. Stops and undoes everything when a file is held by a running game.
# unreal/export/TOWN.json stays the new one (its .bin was not kept), so WORLD's inspect.sh shows the NEW town until TOWN is built again.
# R= other root and HERO= other last command are only for the test (back_test.sh)
R=${R:-C:/Backyard}; cd "$R" || exit 1; G=work/TOWN_good_1822; C=unreal/Backyard/Content; O=work/TOWN_out_$(date +%H%M%S); bad=0
for f in TOWN HS_B1 Maps/TOWN.umap Maps/HS_B1.umap doors_TOWN.json lights_TOWN.json interact_TOWN.json fronts.json footprints.json; do [ -e "$G/$f" ] || { echo "MISSING in the saved state: $f"; bad=1; }; done
[ $bad = 1 ] && exit 1
MOVE="$C/TOWN $C/HS_B1 $C/Maps/TOWN.umap $C/Maps/HS_B1.umap world/doors/TOWN.json world/lights/TOWN.json world/interact/TOWN.json world/src/TOWN/fronts.json world/src/TOWN/footprints.json"
for a in 2 3 4 5; do MOVE="$MOVE $C/Maps/HS_B$a.umap world/doors/HS_B$a.json world/lights/HS_B$a.json"; done
if [ "$1" = check ]; then for f in $MOVE; do [ -e "$f" ] && echo "would move $f" || echo "is not there: $f"; done; echo "saved files $(find $G -type f | wc -l)"; exit 0; fi
DONE=""; undo() { echo "STOPPED at $1: a running game holds it? Everything goes back as it was"; for q in $DONE; do mv "$O/$q" "$q" || echo "COULD NOT PUT BACK $q, it lies in $O"; done; exit 1; }
for f in $MOVE; do [ -e "$f" ] || continue; mkdir -p "$O/$(dirname $f)"; mv "$f" "$O/$f" || undo "$f"; DONE="$f $DONE"; done
cp -r $G/TOWN $C/TOWN && cp -r $G/HS_B1 $C/HS_B1 && cp $G/Maps/TOWN.umap $G/Maps/HS_B1.umap $C/Maps/ && cp $G/doors_TOWN.json world/doors/TOWN.json && cp $G/lights_TOWN.json world/lights/TOWN.json && cp $G/interact_TOWN.json world/interact/TOWN.json && cp $G/fronts.json $G/footprints.json world/src/TOWN/ || { echo "COPY FAILED, the state before lies in $O"; exit 1; }
n=0; for d in TOWN HS_B1; do diff -rq $G/$d $C/$d >/dev/null || n=1; done; [ $n = 0 ] && echo "BACK ok, the state before lies in $O" || { echo "COPY IS NOT EQUAL"; exit 1; }
if [ -n "$HERO" ]; then $HERO; else cd unreal/tools && ./hero.sh STORE; fi
