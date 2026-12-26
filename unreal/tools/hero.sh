#!/bin/bash
# hero.sh PATCH [pictures] [import steps]      the two hero patches. PATCH = STORE or HOME. Goes first in the Unreal queue.
#   ./hero.sh STORE                                        makes /Game/Maps/Test_HERO_STORE (only when a level was added or is missing, else it says "up to date")
#   ./hero.sh STORE my_shots.json                          pictures in it. Instead of a json: a name of a standard view set in board/hero (STORE.json, HOME.json): ./hero.sh STORE std
#   ./hero.sh STORE std ue_area.py TOWN inc=1              import first (steps of ue_chain.py, several divided by a lone +), then the pictures, in as few queue turns as possible
#   ./hero.sh STORE - ue_area.py TOWN inc=1                only the import
# The map only points to the area levels, so after an import it is right by itself. Your level is in it if it stands in the list below, or if its name starts with HS_ (STORE) or HH_ (HOME): no need to ask anybody.
H="$HOME/demos/backyard-pov"; T="$H/unreal/tools"; D="$H/unreal/Backyard/Content/Maps"; P=$1; S=$2; shift 2 2>/dev/null || shift $#
case $P in
 STORE) L="WORLD TOWN GROCER SIGNS SHOPSIGNS FL_TOWN FL_JOINT FL_HERO_STORE SOUND"; X=HS_;;
 HOME)  L="WORLD FRONT SHELL DOOR EXTERIOR HALL KITCHEN LIVING PROPS LAWN YARD YARDGATE TREES PLANTS LIFE STREET FL_WORLD FL_STREET FL_FRONT FL_JOINT FL_HERO_HOME SOUND"; X=HH_;;
 *) sed -n 2,8p "$0"; exit 1;;
esac
Q() { for a in $L $(ls "$D" | sed -n "s/^\($X.*\)\.umap$/\1/p"); do [ -f "$D/$a.umap" ] && echo -n "$a "; done; }
cd "$T"; M=Test_HERO_$P; N="$H/board/hero/.$P.levels"
if [ $# -gt 0 ]; then n=$(echo "$*" | tr -c 'A-Za-z0-9\n' _ | cut -c1-24); MAXS=${MAXS:-2400} ./ue.sh ue_chain.py ${M}_$n "$@" | grep -E "FAILED|CHAIN|not saved|NOT SAVED|could not|actors|Error|waited|instances" | cut -c1-240 | tail -20; grep -aq "BY CHAIN ok" ue_ue_chain_${M}_$n.log || { echo "IMPORT FAILED, full log: unreal/tools/ue_ue_chain_${M}_$n.log"; exit 1; }; fi
W=$(Q); if [ "$W" != "$(cat "$N" 2>/dev/null)" ] || [ ! -f "$D/$M.umap" ]; then ./main.sh $M $W | grep -E "done|FAILED|Error" | cut -c1-200; [ -f "$D/$M.umap" ] && echo -n "$W" > "$N"; echo "map $M: $W"; else echo "map $M up to date: $W"; fi
[ -z "$S" ] || [ "$S" = - ] && exit 0
[ "$S" = std ] && S="$H/board/hero/$P.json"; MAP=/Game/Maps/$M ./shots.sh "$S" | grep -E "BYSHOT|Fatal|waited|Error" | cut -c1-160
