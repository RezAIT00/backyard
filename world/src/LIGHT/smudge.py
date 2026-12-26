"""smudge.py    the coat and hat wall from the film cameras f0372 and f0388 (door open) with other occlusion settings -> smudge.json, checks/LIGHT/smudge.   smudge.py sheet = the hat enlarged, film light first, all variants, plus the darkening beside the hat and in the corner in percent. LIGHT"""
import json,sys; R="C:/Backyard/"; W=R+"world/src/LIGHT/"; A="r.Lumen.ScreenProbeGather."; S=A+"ShortRangeAO"
B={S:1,S+".HardwareRayTracing":0,S+".BentNormal":1,S+".HorizonSearch.VisibilityBitmask":0,S+".SlopeCompareToleranceScale":.5,A+"DownsampleFactor":16,A+"NumAdaptiveProbes":8,A+"ScreenTraces":1,"r.Lumen.HardwareRayTracing.LightingMode":1,A+"SpatialFilterProbes":1,A+"RadianceCache":1}
V=dict(base={},noao={S:0},hwao={S+".HardwareRayTracing":1},bitmask={S+".HorizonSearch.VisibilityBitmask":1},bent0={S+".BentNormal":0},ds8={A+"DownsampleFactor":8},ds8noao={A+"DownsampleFactor":8,S:0},noscreen={A+"ScreenTraces":0},base2={})
if __name__=="__main__" and sys.argv[1:]!=["sheet"]:
    ev=json.load(open(W+"doorway_ev.json")); d=json.load(open(W+"doorway.json")); c={s["name"]:s for s in d["shots"]}; sh=[]
    for n in ("f0372","f0388"):
        for i,(k,v) in enumerate(V.items()): sh.append(dict(c[n],name=f"{n}_{k}",ev=ev[n],settle=240 if i==0 else 100,cmds=c[n]["cmds"]+[f"{a} {b}" for a,b in {**B,**v}.items()]))
    json.dump(dict(out=R+"checks/LIGHT/smudge",settle=100,measure=10,shots=sh),open(W+"smudge.json","w"),indent=0); print(len(sh))
