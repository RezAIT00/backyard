"""Writes Config/DefaultScalability.ini: quality levels Low 0, Medium 1, High 2, Ultra 3 for this game.   python scal.py = as in the HOME package of 25 Dec. python scal.py a = step A, 2 instead of 4 shadow rays per lamp, and mirrors on glass at Light and Medium too, for the final package (yes from MANAGER 20:02, checks/LIGHT/_lr2.jpg)
The engine's Low and Medium turn Lumen off (black rooms) and remove the grass, so light and mirrors are the engine's levels moved by one, never without Lumen; grass is thinned at most to half."""
import re, sys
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
P = "r.Lumen.ScreenProbeGather."; 
for i in range(4): O[G + str(i)].update({P + "ShortRangeAO.HorizonSearch.ForegroundSampleRejectDistanceFraction": .04, P + "ShortRangeAO.DownsampleFactor": 2, P + "IntegrateDownsampleFactor": 2})      # 25 Dec 17:55, short range occlusion: at the engine's .3 a dog leash 2 cm off the wall counts as solid down to the wall (soft dark smudges round thin things, shaded lawn at 76 to 83 % of the film's light). .04 = as near to the film as real rays, no extra cost (aot.py, aofilm.py)
R = "ReflectionQuality@"; put(R + "0", R + "2", r__Lumen__Reflections__ScreenSpaceReconstruction__NumSamples=1); put(R + "1", R + "2"); put(R + "2", R + "3", **{"r.Lumen.Reflections.DownsampleFactor": 2, "r.Lumen.Reflections.DownsampleCheckerboard": 1}); O[R + "0"]["r.Lumen.Reflections.DownsampleCheckerboard"] = O[R + "1"]["r.Lumen.Reflections.DownsampleCheckerboard"] = 0; put(R + "3", R + "3", **{"r.Lumen.TranslucencyReflections.FrontLayer.Enable": 1, "r.Lumen.Reflections.DownsampleFactor": 2, "r.Lumen.Reflections.DownsampleCheckerboard": 1})      # half the reflection rays: -2 ms in the shop, difference .1 to .5 of 255
if "a" in sys.argv[1:]:
    for i in (0, 1): O[R + str(i)].update({"r.Lumen.TranslucencyReflections.FrontLayer.Allow": 1, "r.Lumen.TranslucencyReflections.FrontLayer.Enable": 1})      # glass mirrors the room instead of the bare sky, .2 ms
    put(G + "0", G + "2", **{k: v for k, v in O[G + "1"].items()})      # Light: the room light of Medium. The engine's own lowest one is a coarse light volume: daylight came through the walls, panes milky, dark shapes on the wall (checks/LIGHT/_low.jpg)
for i, d in enumerate((.5, .75, 1, 1)): put(f"FoliageQuality@{i}", f"FoliageQuality@{i}", **{"foliage.DensityScale": d, "grass.DensityScale": d})
for i in range(4): put(f"EffectsQuality@{i}", f"EffectsQuality@{i}", **{"r.SceneColorFormat": 4})      # the eye's helper pictures hold negative numbers, format 3 has none
for i, m in enumerate((2500, 4000, 6000, 9000)): put(f"TextureQuality@{i}", f"TextureQuality@{i}", **{"r.Streaming.PoolSize": m})      # MB. The engine's 1000 made textures blurry on the walk (GAME 08:09: over a 3.9 GB budget)
A = "ShadowQuality@"; put(A + "0", A + "1"); put(A + "1", A + "2"); put(A + "3", A + "3", **{"r.Shadow.Virtual.SMRT.RayCountLocal": 2 if "a" in sys.argv[1:] else 4, "r.Shadow.Virtual.ResolutionLodBiasDirectional": 0.0, "r.Shadow.Virtual.ResolutionLodBiasDirectionalMoving": 0.0})      # 4 rays per lamp -1.8 ms in the shop, sun shadow as on High -.5 ms at home: neither can be told apart in stills (pf2, qlap)
open("C:/Backyard/unreal/Backyard/Config/DefaultScalability.ini", "w").write("; written by world/src/LIGHT/scal.py, do not edit by hand. 0 Low, 1 Medium, 2 High, 3 Ultra\n" + "".join(f"\n[{s}]\n" + "".join(f"{a}={v}\n" for a, v in d.items()) for s, d in O.items()))
for s, d in O.items(): print(s, len(d))
