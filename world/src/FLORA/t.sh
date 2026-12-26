#!/bin/bash
# t.sh NAME ...  tree look: five views in Cycles, then one sheet
cd ~/demos/backyard-pov/unreal/tools; for n in "$@"; do ./bl.sh - ../../world/src/FLORA/cyc.py ../../world/src/FLORA/job_$n.json w=${W:-960} s=${S:-64} 2>&1 | grep -E "Error|error|CY plants|missing"; done
cd ../../checks/FLORA; F=""; for v in base bark up 10 60; do for n in "$@"; do F="$F cy/${n}_$v.jpg"; done; done; python ../../world/src/FLORA/mont.py cy/_t.jpg $# 960 $F
