#!/bin/bash
# after t1.sh: exporter fix goes in only if the test bake is clean, then everything of HOUSE once
R="$HOME/demos/backyard-pov"; cd "$R/unreal/tools"; H=../../world/src/HOUSE
until grep -q "^== SHELL\|Traceback\|Error" /tmp/t1.log; do sleep 5; done; cat /tmp/t1.log | tail -12
python - <<'P' || { echo "TEST NOT CLEAN, exporter not changed"; exit 1; }
import re, sys
s = open(r"C:/Backyard/unreal/tools/run_SHELL.log", encoding="utf8", errors="replace").read(); a = open(sys.argv[1] if len(sys.argv) > 1 else __import__("os").environ["TEMP"] + "/t1.log", encoding="utf8", errors="replace").read() if False else ""
sys.exit(0 if re.search(r"X SHELL .*DONE", s) and "Traceback" not in s else 1)
P
m=$(grep "^== SHELL" /tmp/t1.log | sed 's/.*: \([0-9.]*\) of.*/\1/'); python -c "import sys; sys.exit(0 if float('$m') < .5 else 1)" || { echo "still squashed: $m"; exit 1; }
if cmp -s export_area.py $H/export_area.before_uvturn.py; then cp export_area.py export_area.v1.py; mv export_area_uvturn_test.py export_area.py; echo "EXPORTER CHANGED"; else echo "somebody changed export_area.py meanwhile, stop"; exit 1; fi
film=1 $H/bko.sh KITCHEN PROPS LIVING DOOR EXTERIOR; $H/bb.sh HALL FRONT
python $H/aniso.py SHELL KITCHEN PROPS LIVING DOOR EXTERIOR HALL FRONT | grep "=="; echo "R8 END"
