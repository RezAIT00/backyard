"""Writes Config/DefaultScalability.ini: quality levels Low 0, Medium 1, High 2, Ultra 3 for this game.   python scal.py
The engine's Low and Medium turn Lumen off (black rooms) and remove the grass, so light and mirrors are the engine's levels moved by one, never without Lumen; grass is thinned at most to half."""
import re
B = open("C:/Program Files/Epic Games/UE_5.8/Engine/Config/BaseScalability.ini", encoding="utf-8").read(); S = {}
for l in B.splitlines():
    m = re.match(r"\[(.+)\]", l)
    if m: c = S.setdefault(m[1], {}); continue
    m = re.match(r"([\w.]+)\s*=\s*([^\s;]+)", l)
    if m: c[m[1]] = m[2]
O = {}
def put(sec, *src, **k):
    d = {}
    for s in src: d.update(S[s])
    d.update({a.replace("__", "."): v for a, v in k.items()}); base = S.get(sec, {}); O[sec] = {a: v for a, v in d.items() if str(base.get(a)) != str(v)}
G = "GlobalIlluminationQuality@"; put(G + "0", G + "1"); put(G + "1", G + "2", r__Lumen__ScreenProbeGather__TwoSidedFoliageBackfaceDiffuse=1, r__Lumen__HardwareRayTracing__HitLighting__Allowed=0); put(G + "2", G + "3")
put(G + "3", G + "3", r__Lumen__ScreenProbeGather__RadianceCache__NumProbesToTraceBudget=300)      # hit lighting on from High up: without it the room is 4 % darker with blotches up to 29 of 255, it costs about 2 ms. a probe every 8 pixels instead of 16 is invisible (0.6 to 1.7 of 255) and costs 1.6 to 7.7 ms, so it stays 16
R = "ReflectionQuality@"; put(R + "0", R + "2", r__Lumen__Reflections__ScreenSpaceReconstruction__NumSamples=1); put(R + "1", R + "2"); put(R + "2", R + "3"); put(R + "3", R + "3", **{"r.Lumen.TranslucencyReflections.FrontLayer.Enable": 1})
for i, d in enumerate((.5, .75, 1, 1)): put(f"FoliageQuality@{i}", f"FoliageQuality@{i}", **{"foliage.DensityScale": d, "grass.DensityScale": d})
for i in range(4): put(f"EffectsQuality@{i}", f"EffectsQuality@{i}", **{"r.SceneColorFormat": 4})      # the eye's helper pictures hold negative numbers, format 3 has none
for i, m in enumerate((2500, 4000, 6000, 9000)): put(f"TextureQuality@{i}", f"TextureQuality@{i}", **{"r.Streaming.PoolSize": m})      # MB. The engine's 1000 made textures blurry on the walk (GAME 08:09: over a 3.9 GB budget)
A = "ShadowQuality@"; put(A + "0", A + "1"); put(A + "1", A + "2")
open("C:/Backyard/unreal/Backyard/Config/DefaultScalability.ini", "w").write("; written by world/src/LIGHT/scal.py, do not edit by hand. 0 Low, 1 Medium, 2 High, 3 Ultra\n" + "".join(f"\n[{s}]\n" + "".join(f"{a}={v}\n" for a, v in d.items()) for s, d in O.items()))
for s, d in O.items(): print(s, len(d))
