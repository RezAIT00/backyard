#!/bin/bash
# ground.sh   after WORLD, STREET or TOWN changed the ground: measure it, set all my plantings on it again, check the contact. Then import: ./hero.sh HOME - ue_flora.py plant FL_STREET + ...
cd ~/demos/backyard-pov/unreal/tools; W="C:/Backyard/assets/WORLD_py/Scripts/python.exe"; F=../../world/src/FLORA
for p in HOME STORE; do python q.py chk --max 900 -- "$W" -X utf8 $F/groundmap.py $p 2>&1 | grep "ground map\|Error"; done
(cd $F; python plantings.py joints again:FL_STREET,FL_WORLD,FL_WFIELD,FL_HERO_HOME,FL_FRONT,FL_HERO_STORE,FL_TOWN 2>&1 | grep -v "^  moved\|instances of" | cut -c1-380)
for p in HOME STORE; do echo "=== $p"; python q.py chk --max 900 -- "$W" -X utf8 $F/contact.py $p 2>&1 | grep -v "^  \|note" | cut -c1-600; cut -c1-150 ../../checks/FLORA/contact_$p.txt | head -${N:-30}; done
