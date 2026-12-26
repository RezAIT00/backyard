#!/bin/bash
# bake.sh AREA...   Blender -> unreal/export/AREA.{bin,json}. Film areas come from the film's publish folder, new areas from world/blend/AREA.blend. Log: unreal/tools/run_AREA.log
R="$HOME/demos/backyard-pov"; T="$R/unreal/tools"
for a in "$@"; do f="$R/world/blend/$a.blend"; [ -f "$f" ] || f="$R/scene/backyard-pov-scene/publish/$a.blend"; MAXS=1800 "$T/bl.sh" "$f" "$T/export_area.py" $a "$(cygpath -m $R/unreal/export)" > "$T/run_$a.log" 2>&1; grep -E "^X .*(DONE|FAILED|joined|WARN)|Error|Traceback" "$T/run_$a.log" | tail -${TAIL:-6} | cut -c1-250; done
