#!/bin/bash
# [J=3] blinkall.sh NAME [NAME ...]   blink.py over whole films in film/, 9 parts, J at once with low priority (start through viaq.sh; J=9 only when nobody measures) -> film/NAME_blink.txt / .jpg
cd "$(dirname "$0")/../../../.."; Y=assets/WORLD_py/Scripts/python.exe; F=checks/WORLD/inspect/film
for n in "$@"; do rm -f $F/${n}_blink_*.txt; for k in 0 1 2 3 4 5 6 7 8; do while (( $(jobs -rp | wc -l) >= ${J:-3} )); do wait -n; done; nice -n 19 $Y world/src/WORLD/inspect/blink.py $F/$n.mp4 $k 9 & done; wait; echo $n; nice -n 19 $Y world/src/WORLD/inspect/blink.py $F/$n.mp4 sheet; done
