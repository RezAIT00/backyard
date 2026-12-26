#!/bin/bash
# go.sh NAME ids... look=cams [w= s=]   test build of some parts with Cycles pictures (blend TOWN_T)
cd C:/Backyard/unreal/tools; ./bl.sh - ../../world/src/TOWN/build.py "$@" out=${OUT:-TOWN_T} > /tmp/town_$OUT.log 2>&1; grep -v "^Fra\|^Saved\|^$\|^Time\|Read blend" /tmp/town_$OUT.log | tail -${TAIL:-25} | cut -c1-420
