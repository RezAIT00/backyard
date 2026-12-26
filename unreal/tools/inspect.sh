#!/bin/bash
# inspect.sh PATCH [float zfight poke holes] ...   finds faults in what the game has (see inspect_patch.py). No Blender, no Unreal. Through the queue (own lane chk, one at a time) because of its memory, 4 to 7 GB.
# inspect.sh list LEVEL ...                        reads levels again after an import (inside Unreal, a minute): what stands where, for the runs above
cd "$HOME/demos/backyard-pov/unreal/tools"
if [ "$1" = list ]; then shift; exec ./ue.sh ue_levels.py "$@"; fi
exec python q.py chk --max 1800 -- "$(cygpath -m "$HOME/demos/backyard-pov/assets/WORLD_py/Scripts/python.exe")" -X utf8 inspect_patch.py "$@"
