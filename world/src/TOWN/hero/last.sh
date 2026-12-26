#!/bin/bash
# last.sh     the one import of 25 Dec evening: TOWN and the blocks HS_B2 .. HS_B5 in ONE chain (houses leave TOWN and arrive in the blocks at the same time), then BC7, then the pictures checks/TOWN/g2.json.  last.sh check = only the checks
# back to the state of 18:22: hero/back.sh
cd C:/Backyard; ok=1
for a in TOWN HS_B2 HS_B3 HS_B4 HS_B5; do
  j=unreal/export/$a.json; [ -f "$j" ] || { echo "$a: no export"; ok=; continue; }
  [ "$j" -nt "world/blend/$a.blend" ] || { echo "$a: export older than the blend"; ok=; }
  l=unreal/tools/run_$a.log; grep -qE "^X $a .*DONE" $l && ! grep -qE "ERROR|Error  |returns null|crash.txt" $l || { echo "$a: the bake did not end cleanly, see $l"; ok=; }
done
python - <<'P' || ok=
import json,re,sys
R="C:/Backyard/"; H=re.search(r"HERO = (\(.*\))",open(R+"world/src/TOWN/build.py",encoding="utf8").read()); H=eval(H.group(1)); bad=0
N={a:[m["name"] for m in json.load(open(R+f"unreal/export/{a}.json"))["meshes"]] for a in ("TOWN","HS_TOWN","HS_B1","HS_B2","HS_B3","HS_B4","HS_B5")}
for h in H:
    if h in ("grocer","dime","carpark"): continue
    w=[a for a in N if any(n==f"{a}_{h}" or re.match(rf"{a}_{h}_s\d",n) for n in N[a])]; print(h,w); bad|=len(w)!=1 or w[0]=="TOWN"
sys.exit(bad)
P
[ "$ok" ] || { echo "NOT READY"; exit 1; }; [ "$1" = check ] && exit 0
A=""; for a in HS_B2 HS_B3 HS_B4 HS_B5; do A="$A + ue_area.py $a inc=1"; done
cd unreal/tools; MAXS=3000 ./hero.sh STORE ${1:-../../checks/TOWN/g2.json} ue_area.py TOWN inc=1 $A + ../../world/src/TOWN/hero/ue_bc7.py HS_B2 HS_B3 HS_B4 HS_B5
