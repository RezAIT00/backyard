#!/bin/bash
# [P=9] filmcheck.sh NAME   (P = number of parts, 3 run at a time; default 3) looks through checks/WORLD/inspect/film/NAME.mp4 for single flashes (flash.py, in P parts) and crawling edges (flick.py) -> NAME_flash0..2.jpg, NAME_flick.jpg, numbers in NAME_check.txt
# a part that dies because the machine's memory is full for a moment is tried again up to 4 times, 20 s later; "FAILED" at the end of NAME_check.txt = a part of the film was NOT looked at
D="$(cd "$(dirname "$0")/../../../.." && pwd -W)"; F="$D/checks/WORLD/inspect/film"; Y="$D/assets/WORLD_py/Scripts/python.exe"; T="$D/unreal/tools"; rm -f "$F/$1"_bad*
S=$("$Y" -c "import cv2,sys; c=cv2.VideoCapture(sys.argv[1]); print(round(c.get(7)/c.get(5)/int(sys.argv[2])+.1,2))" "$F/$1.mp4" ${P:=3}); S=${S//$'\r'/}
run() { local o="$1" n="$2"; shift 2; for k in 1 2 3 4; do "$Y" "$@" > "$o" 2>&1 && return; sleep 20; done; echo "part $n" > "${o%.txt}_bad"; }
run "$F/$1_fx.txt" x "$T/flick.py" "$F/$1.mp4" "$F/$1_flick.jpg" &
for ((i=0;i<P;i++)); do a=$("$Y" -c "print(round($i*$S,2),round(($i+1)*$S+.2,2))"); run "$F/$1_f$i.txt" $i "$T/flash.py" "$F/$1.mp4" "$F/$1_flash$i.jpg" ${a//$'\r'/} & (( i % 3 == 2 )) && wait $!; done; wait
for i in $(seq 0 $((P-1))) x; do echo "== part $i"; cat "$F/$1_f$i.txt"; done > "$F/$1_check.txt"; cat "$F/$1"_f*_bad 2>/dev/null | sed 's/^/FAILED /' >> "$F/$1_check.txt"; rm -f "$F/$1"_f[0-9]*.txt "$F/$1"_f*_bad "$F/$1_fx.txt"; echo ENDE >> "$F/$1_check.txt"
