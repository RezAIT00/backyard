#!/bin/bash
# build.sh [BackyardEditor|Backyard]   compiles the C++ code. Running Unreals keep their old code, new ones wait the minute it takes. Only GAME calls it.
T=$(cygpath -m "$HOME/demos/backyard-pov/unreal/tools"); python "$T/q.py" build --max 1800 -- python "$T/swap_and_compile.py" ${1:-BackyardEditor} 2>&1 | grep -E "error|Result|fatal|Total exec|Unable|Traceback|Error|^\[q\]" | head -25
