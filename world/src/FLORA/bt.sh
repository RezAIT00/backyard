#!/bin/bash
# bt.sh NAME ...   builds the named trees in Unreal, five minutes per turn, until none is left
cd ~/demos/backyard-pov/unreal/tools; for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
 X=""; [ $i = 1 ] && [ "$SPRAYS" = 1 ] && X="ue_flora.py mesh sprays +"
 MAXS=2400 ./ue.sh ue_chain.py FL_HERO_trees $X ue_flora.py trees "$@" 2>&1 | grep -E "BY |Error|FAILED|waited" | cut -c1-220 | tail -12
 grep -aq "trees done, 0 left" ue_ue_chain_FL_HERO_trees.log && break; done
