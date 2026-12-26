#!/bin/bash
# go.sh SHOTS [stages]     WORLD's own chain. stages: any of g (geo.py) q (geo.py quick) p (props.py) m (merge) u (import) l (test level) s (shots + sheet). ONLY=wildcard for the import. stage a = import + plantings (PLANT=FL_X+FL_Y, PLANT=no) + test level in ONE turn of the queue. Example: go.sh s1 pmuls
H="$HOME/demos/backyard-pov"; W="$H/world/src/WORLD"; T="$H/unreal/tools"; P="C:/Python314/python.exe"; C="$H/checks/WORLD"; S=$1; st=${2:-ls}; cd "$W"
w=$(cygpath -m "$W"); c=$(cygpath -m "$C")
[[ $st == *g* ]] && "$P" $w/geo.py | tail -4; [[ $st == *q* ]] && "$P" $w/geo.py quick | tail -4
[[ $st == *p* ]] && { "$P" $w/props.py || exit 1; }; [[ $st == *m* ]] && "$P" $w/merge.py
cd "$T"; [[ $st == *a* ]] && { p=${PLANT:-FL_WORLD+FL_WFIELD}; [ $p = no ] && p=; ar=${AREAS:-WORLD FL_WORLD FL_WFIELD}; BY_RM=$(cygpath -am ../Backyard/Content/Maps/${LV:-Test_WORLD}.umap) MAXS=2400 ./ue.sh ue_world_all.py x inc=1 ${ONLY:+only=$ONLY} plant=$p map=${LV:-Test_WORLD}:${ar// /+} | grep -aE "FAILED|ALL|actors|Error|could not|plant|waited|FL_" | tail -30 | cut -c1-260; grep -aq "BY WORLD ALL ok" ue_ue_world_all_x.log || { echo IMPORT FAILED; exit 1; }; }
[[ $st == *u* ]] && { ./ue.sh ue_world.py x inc=1 ${ONLY:+only=$ONLY} | tail -6; grep -aqE "Traceback|executed with errors" ue_ue_world_x.log && { echo "IMPORT FAILED"; grep -aE "Error:" ue_ue_world_x.log | tail -4 | cut -c40-240; exit 1; }; }; [[ $st == *l* ]] && ./main.sh ${LV:-Test_WORLD} ${AREAS:-WORLD} | tail -2
[[ $st == *s* ]] && { MAP=/Game/Maps/${LV:-Test_WORLD} ./shots.sh $c/$S.json 2>&1 | grep -aE "BYSHOT|Fatal|waited" | cut -c1-120 | tail -40; "$P" $w/walk.py sheet $c/$S $c/$S.jpg; }
