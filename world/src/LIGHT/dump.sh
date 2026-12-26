#!/bin/bash
# dump.sh [MAP]    film cameras in Unreal with linear light, surface colour and normals as EXR -> checks/LIGHT/dump (film_dump.json), then lin.py
cd "$HOME/demos/backyard-pov"; S=unreal/Backyard/Saved/Screenshots/WindowsEditor; D=checks/LIGHT/dump; mkdir -p $D; [ -z "$NORUN" ] && { M=$(mktemp); OWN=1 MAP=/Game/Maps/${1:-Test_LIGHT} unreal/tools/shots.sh world/src/LIGHT/film_dump.json 960 540 | tail -14; } || M=$2
python - "$S" "$D" "$M" <<'P'
import sys, os, json, glob, re; S,D,M=sys.argv[1:]; t=os.path.getmtime(M) if M else 0; n=[s["name"] for s in json.load(open("world/src/LIGHT/film_dump.json"))["shots"]]
b=sorted({f[:15] for f in os.listdir(S) if re.match(r"ScreenShot\d{5}_SceneColor\.exr",f) and os.path.getmtime(S+"/"+f)>t}); print(len(b),"sets for",len(n),"cameras")
if len(b)==len(n):
    for a,k in zip(b,n):
        for f in glob.glob(f"{S}/{a}*"): os.replace(f,f"{D}/{k}{os.path.basename(f)[15:]}")
P
