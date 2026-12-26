#!/bin/bash
# face.sh STORE|HOME eye.csv [r=.14]   what the face passes through on a walk (eye.csv is in the OUT folder of walk.sh). See face.py
cd "$HOME/demos/backyard-pov/unreal/tools"; exec python q.py chk --max 900 -- "$(cygpath -m "$HOME/demos/backyard-pov/assets/WORLD_py/Scripts/python.exe")" -X utf8 face.py "$@"
