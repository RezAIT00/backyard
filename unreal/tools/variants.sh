#!/bin/bash
# variants.sh OUTFOLDER MAP walk.json TO name=engine-start-settings ...   GAME: the same short walk with several START settings, one start each, in one quiet window. Start: python q.py quiet --max 360 -- "C:/Program Files/Git/bin/bash.exe" variants.sh ...
#   a setting is  key:value,key:value  ('-' = as is, 'cmd:by.VideoMemory 24000' = a console command). Result: OUTFOLDER/table.txt
cd "$HOME/demos/backyard-pov/unreal/tools"; export MSYS2_ARG_CONV_EXCL='*' SPEED=walk; O=$1; export MAP=/Game/Maps/$2 WALKPATH=$3 TO=$4 MAXS=${EACH:-95}; shift 4; mkdir -p $O; : > $O/table.txt
for v in "$@"; do echo "$(date +%X) ${v%%=*}" | tee -a $O/table.txt
 n=${v%%=*}; s=${v#*=}; X=""; C=""; case "$s" in -) ;; cmd:*) C="${s#cmd:}";; *) for k in ${s//,/ }; do X="$X${X:+,}[SystemSettings]:${k%%:*}=${k#*:}"; done; X="-ini:Engine:$X";; esac
 t0=$(date +%s); OUT=$O/$n CMDS="$C" EXTRA="-ByTex $X" ./walk.sh time 2560 1440 > $O/$n.txt 2>&1
 { echo "$n ($(($(date +%s) - t0)) s)  $s"; grep -hE "frame ms|gpu ms|video memory:|exit [1-9]" $O/$n.txt; awk -F, 'NR>1{n++; a+=$2>33.4; b+=$2>50; g+=$3>33.4} END{print "   frames " n ", over 33 ms " a ", over 50 ms " b ", card over 33 ms " g}' $O/$n/frames.csv; } | tee -a $O/table.txt
done
