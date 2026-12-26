#!/bin/bash
# qspike.sh    the HOME walk three times from a fresh start, each alone on the machine: as is, texture pool 24 GB, textures swapped in small bites (GAME's question) -> frames over 33 and 50 ms
cd "$HOME/demos/backyard-pov"
for v in "asis|stat none" "pool24|by.VideoMemory 24000" "small|by.TextureSpeed 50"; do n=${v%%|*}; O=checks/LIGHT/qs_$n; QUIET=1 MAXS=200 SPEED=walk LINES_MAX=8 CMDS="${v#*|}" OUT=$PWD/$O MAP=/Game/Maps/Test_HERO_HOME WALKPATH=world/src/MANAGER/walk_home.json unreal/tools/walk.sh time 2560 1440 > $O.out 2>&1
python - $n $O <<'P'
import csv,sys,numpy as np
F=list(csv.DictReader(open(sys.argv[2]+"/frames.csv"))); m=np.array([float(f["ms"]) for f in F]); g=np.array([float(f["gpu"]) for f in F]); print(f"{sys.argv[1]:7s} {len(m)} frames, frame middle {np.median(m):.1f} 99% {np.percentile(m,99):.1f} worst {m.max():.0f} ms, card middle {np.median(g):.1f}, over 33 ms: {(m>33.4).sum()}, over 50 ms: {(m>50).sum()}")
P
done
