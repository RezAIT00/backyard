#!/bin/bash
# go.sh "UE STEPS" MAP SHOTS.json [w h]   build steps, then pictures. stops at the first error
cd ~/demos/backyard-pov/unreal/tools; if [ -n "$1" ]; then o=$(./ue.sh ue_flora.py $1 2>&1 | cut -c1-230); echo "$o" | grep -vE "LogInit.*Error"; echo "$o" | grep -q "Error" && exit 1; fi
[ -n "$2" ] && MAP=/Game/Maps/$2 ./shots.sh ../../world/src/FLORA/$3 ${4:-1920} ${5:-1080} | cut -c1-200; date
