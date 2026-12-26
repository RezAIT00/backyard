"""One film, the same metres again and again, other settings on every pass: which setting causes a flicker? LIGHT.  walk_ab.py store|home  writes walk_ab_NAME.json (path), walk_ab_NAME_sets.json and prints the AT= string"""
import json, math, sys
W=dict(store=([[118.071,-291.794,-5.16],[118.221,-293.689,-5.16],[118.224,-294.896,-5.16],[118.688,-299.07,-5.16]],
  [("warm","stat none"),("base","stat none"),("noblur","r.MotionBlurQuality 0"),("smooth","r.MotionBlurQuality 4;r.MotionBlurSeparable 1"),
   ("nb_hist200","r.MotionBlurSeparable 0;r.MotionBlurQuality 0;r.TSR.History.ScreenPercentage 200;r.TSR.History.UpdateQuality 3"),("nb_flick0","r.TSR.History.ScreenPercentage 100;r.TSR.History.UpdateQuality 2;r.TSR.ShadingRejection.Flickering 0"),("nb_sp100","r.TSR.ShadingRejection.Flickering 1;r.ScreenPercentage 100")]),
 home=([[.9,-4.8,0],[.25,-3.4,0],[.2,-2.4,0]],
  [("warm","stat none"),("base","stat none"),("noblur","r.MotionBlurQuality 0"),("front0","r.Lumen.TranslucencyReflections.FrontLayer.Enable 0"),("tq1","r.Lumen.TranslucencyReflections.FrontLayer.Enable 1;r.Shadow.Virtual.TranslucentQuality 1"),
   ("noshadow","r.Shadow.Virtual.TranslucentQuality 0;ShowFlag.DynamicShadows 0"),("nocache","ShowFlag.DynamicShadows 1;r.Shadow.Virtual.Cache 0"),("base2","r.Shadow.Virtual.Cache 1")]))
n=sys.argv[1]; A,S=W[n]; P=list(A)
for i in range(len(S)): P+=(A[1:] if i else [])+A[::-1][1:]
json.dump({"path":P},open(f"world/src/LIGHT/walk_ab_{n}.json","w")); L=sum(math.dist(a,b) for a,b in zip(A,A[1:]))*2/1.45
json.dump([[s[0],round(i*L,2),round((i+1)*L,2)] for i,s in enumerate(S)],open(f"world/src/LIGHT/walk_ab_{n}_sets.json","w")); print("#".join(f"{max(i*L-.1,.1):.2f}|{s[1]}" for i,s in enumerate(S)))
