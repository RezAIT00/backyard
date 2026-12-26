#!/bin/bash
# lampt.sh [UP BACK COUNTER]    test lamps into the GROCER level, five linear pictures, numbers, sheets photo|ours|photo. LIGHT
cd "$HOME/demos/backyard-pov"; python world/src/LIGHT/grolamps.py "$@"; (cd unreal/tools; ./ue.sh ue_lamps.py GROCER C:/Backyard/world/src/LIGHT/grocer_lamps.json)
bash world/src/LIGHT/dump1.sh shopd Test_HERO_STORE; python world/src/LIGHT/shoplight.py; python world/src/LIGHT/shopcmp.py checks/LIGHT/shopd
