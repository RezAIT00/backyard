#!/bin/bash
# look.sh [w=..] [s=..] NAME ..     Cycles pictures of the patch with the film's eye curve -> checks/CREEK/look/NAME.jpg
export MSYS2_ARG_CONV_EXCL='*'; R=C:/Backyard; cd /c/Backyard/unreal/tools; B=../../world/blend/CREEKP.blend; [ "$1" = build ] && B=-; ./bl.sh $B ../../world/src/CREEK/patch/look.py "$@" 2>&1 | grep --line-buffered -E "^CY|^BY|Error|error|Traceback|line " | cut -c1-300
n=(); for a in "$@"; do [[ "$a" == *=* || "$a" == build ]] || n+=("$a"); done; C:/Python314/python.exe $R/world/src/CREEK/patch/see.py "${n[@]}" 2>&1 | tail -9
