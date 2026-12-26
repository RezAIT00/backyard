#!/bin/bash
# [PATCH=STORE] homewalk.sh NAME [fwd rev]   films the whole HOME loop (201 m, 134 s: armchair, garden, hall, front door, street, house across, side gate) in both directions, 1080p60, then filmcheck.sh over each -> checks/WORLD/inspect/film/NAME_fwd.mp4 ...
D="$(cd "$(dirname "$0")/../../../.." && pwd -W)"; F="$D/checks/WORLD/inspect/film"; N=$1; shift; [ $# = 0 ] && set -- fwd rev
: ${PATCH:=HOME}      # STORE: GAME's own walk of the store, 166 m (world/game/Test_HERO_STORE.json), copied to film/store_fwd.json and store_rev.json
for a in "$@"; do (cd "$D/unreal/tools"; OUT="$F/${N}_$a" MAP=/Game/Maps/Test_HERO_${PATCH:=HOME} WALKPATH="$F/${PATCH,,}_$a.json" SPEED=walk MAXS=1800 ./walk.sh video "$F/${N}_$a.mp4") > "$F/${N}_$a.txt" 2>&1; ls -la "$F/${N}_$a.mp4"; P=9 "$D/world/src/WORLD/inspect/viaq.sh" "P=9 inspect/filmcheck.sh ${N}_$a" & done; wait; echo ENDE
