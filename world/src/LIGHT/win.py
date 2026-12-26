"""the dark patch in the kitchen window (walk_home, frames 28 to 42): the same camera poses as shots, several settings -> win.json"""
import json,csv,math
R="C:/Backyard/"; E=list(csv.DictReader(open(R+"checks/MGR/homev2/eye.csv"))); S=[]
def pose(i):
    q=E[i]; p,y,r=(math.radians(float(q[k])) for k in ("pitch","yaw","roll")); f=[math.cos(y)*math.cos(p),math.sin(y)*math.cos(p),math.sin(p)]; return dict(pos=[float(q[k]) for k in "xyz"],fwd=f,up=[0,0,1],hfov=78.,ev=.6)
B=["r.Lumen.TranslucencyReflections.FrontLayer.Enable 1","r.Shadow.Virtual.TranslucentQuality 0","r.Shadow.Virtual.Cache 1","r.Shadow.Virtual.SMRT.RayLengthScaleDirectional 8","ShowFlag.DynamicShadows 1","r.MotionBlurQuality 0"]
V=dict(base=[],front0=["r.Lumen.TranslucencyReflections.FrontLayer.Enable 0"],tq1=["r.Shadow.Virtual.TranslucentQuality 1"],cache0=["r.Shadow.Virtual.Cache 0"],ray1=["r.Shadow.Virtual.SMRT.RayLengthScaleDirectional 1.5"],noshadow=["ShowFlag.DynamicShadows 0"])
for v,c in V.items():
    S.append(dict(pose(28),name=f"{v}_w",cmds=B+c,settle=60,measure=1))
    for i in range(30,42): S.append(dict(pose(i),name=f"{v}_{i}",cmds=B+c,settle=1,measure=1))
json.dump(dict(out=R+"checks/LIGHT/win",settle=60,measure=1,profile=False,shots=[dict(S[0],name="w0",settle=400)]+S),open(R+"world/src/LIGHT/win.json","w"),indent=0); print(len(S))
