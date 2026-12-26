#!/bin/bash
# dump1.sh JSON MAP [w h]    any shots json whose cmds hold r.BufferVisualizationDumpFrames (as film_dump.json): EXR of linear light, surface colour, normals per camera -> its "out" as NAME_SceneColor.exr ... Own game
cd "$HOME/demos/backyard-pov"; J=world/src/LIGHT/$1.json; D=checks/LIGHT/$1; mkdir -p $D; M=$(mktemp); OWN=1 MAP=/Game/Maps/$2 unreal/tools/shots.sh $J ${3:-1600} ${4:-900} | tail -5
python - "$M" $J $D <<'P'
import sys,os,json,glob,re; M,J,D=sys.argv[1:]; S="unreal/Backyard/Saved/Screenshots/WindowsEditor"; t=os.path.getmtime(M); n=[s["name"] for s in json.load(open(J))["shots"]]; b=sorted({f[:15] for f in os.listdir(S) if re.match(r"ScreenShot\d{5}_SceneColor\.exr",f) and os.path.getmtime(S+"/"+f)>t}); print(len(b),"sets for",len(n),"cameras")
if len(b)==len(n): [os.replace(f,f"{D}/{k}{os.path.basename(f)[15:]}") for a,k in zip(b,n) for f in glob.glob(f"{S}/{a}*")]
P
