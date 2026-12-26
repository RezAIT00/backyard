#!/bin/bash
# lk.sh OUT.png s off z  ts toff tz  lens  MESHES   look.py seen from places on Mill Road (metre, distance from the middle, height over the ground)
cd "$(dirname "$0")/../../../../unreal/tools"; P=$(python - "$@" <<'P'
import sys; sys.path.insert(0,"C:/Backyard/world"); import plan; a=[float(v) for v in sys.argv[2:8]]
f=lambda s,o,z:"%.3f,%.3f,%.3f"%((lambda q:(q[0],q[1],float(plan.surface(q[0],q[1]))+z))(plan.at("mill_road",s,o)))
print(f(*a[:3]),f(*a[3:6]))
P
); MAXS=600 ./bl.sh - ../../world/src/YARD/look.py "$1" $P $8 ground "${@:9}"
