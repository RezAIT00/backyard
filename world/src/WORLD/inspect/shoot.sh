#!/bin/bash
# shoot.sh PATCH NAME [w h]    takes checks/WORLD/inspect/shots_NAME.json through the picture server, says ENDE in shoot_NAME.txt, pictures become jpg.
# In parts of 25 (the server takes short jobs first, a long one waits for ever); each part begins with a warm-up picture, the first ones are taken before all textures and shapes are there.
D="$HOME/demos/backyard-pov"; O="$D/checks/WORLD/inspect"; Y="$D/assets/WORLD_py/Scripts/python.exe"; cd "$D/unreal/tools"; : > "$O/shoot_$2.txt"; P=$1; case $P in CREEK) M=Test_CREEKP;; *) M=Test_HERO_$P;; esac
N=$("$Y" - "$(cygpath -m "$O/shots_$2.json")" <<'P'
import json,sys,glob,os
f=sys.argv[1]; J=json.load(open(f)); S=[s for s in J["shots"] if not s["name"].startswith("_warm")]; n=0; [os.remove(x) for x in glob.glob(f[:-5]+"__*.json")]
for i in range(0,len(S),25): J["shots"]=[dict(S[i],name=f"_warm{n}{k}") for k in (0,1)]+S[i:i+25]; json.dump(J,open(f"{f[:-5]}__{n}.json","w")); n+=1
print(n)
P
); N=${N//$'\r'/}
for ((i=0;i<N;i++)); do MAP=/Game/Maps/$M ./shots.sh "../../checks/WORLD/inspect/shots_$2__$i.json" ${3:-1600} ${4:-900} 2>&1 | grep -E "BYSHOT|BLACK|rror|waited" | cut -c1-120 >> "$O/shoot_$2.txt" & sleep 1; done; wait
"$Y" - "$(cygpath -m "$O/shots_$2.json")" >> "$O/shoot_$2.txt" 2>&1 <<'P'
import json,sys,os,cv2
d=json.load(open(sys.argv[1]))["out"]; n=0
for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
    if f.startswith("_warm"): os.remove(d+"/"+f); continue
    if f.endswith(".png"): im=cv2.imread(d+"/"+f); cv2.imwrite(d+"/"+f[:-3]+"jpg",im,[1,93]); os.remove(d+"/"+f); n+=1
print("jpg",n)
P
rm -f "$O/shots_$2"__*.json "$D"/unreal/tools/shots_shots_$2__*.log; C:/Python314/python.exe "$(cygpath -m "$D/world/src/WORLD/inspect/matcheck.py")" minutes=60 >> "$O/shoot_$2.txt" 2>&1; echo ENDE >> "$O/shoot_$2.txt"
