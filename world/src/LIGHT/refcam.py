"""refcam.py    writes ref_grocer.json: the cameras in the grocer, for Cycles (ref.py) and Unreal (run.sh ref_grocer Test_HERO_STORE). u to the right, v into the house, yaw 0 = into the shop, 90 = to the right"""
import json, math, numpy as np; R = "C:/Backyard/"; W = np.array(json.load(open(R + "world/src/TOWN/shells.json"))["grocer"]["matrix_uvw_to_film"])
C = dict(door=(7.2, 2.3, 1.68, 0, -6), back=(6.3, 12.6, 1.68, 180, -4), veg=(4.0, 3.4, 1.65, -40, -20), right=(8.6, 6.2, 1.6, 65, -12), low=(5.8, 6.5, 1.0, 40, -14), win=(7.6, 8.2, 1.68, 200, -12)); sh = []
for i, (n, (u, v, w, y, p)) in enumerate(C.items()):
    y, p = math.radians(y), math.radians(p); d = W[:3, :3] @ np.array([math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)]); P = W[:3, :3] @ np.array([u, v, w]) + W[:3, 3]; s = dict(name=n, pos=[round(float(x), 4) for x in P], fwd=[float(x) for x in d], up=[0, 0, 1], hfov=78., ev=.4)
    if i == 0: sh.append({**s, "name": "w_0"})
    sh.append(s)
json.dump(dict(out=R + "checks/LIGHT/ref_ue", settle=200, measure=24, profile=True, shots=sh), open(R + "world/src/LIGHT/ref_grocer.json", "w"), indent=0); print([s["name"] for s in sh])

# Unreal: the same cameras, daylight alone, daylight with lamps, then what the light costs and what finer settings give
K = {"ShowFlag.PointLights": 1, "ShowFlag.SpotLights": 1, "ShowFlag.RectLights": 1, "r.MegaLights.EnableForProject": 0, "r.Lumen.DiffuseIndirect.Allow": 1, "r.Lumen.ScreenProbeGather.DownsampleFactor": 16, "r.LumenScene.Radiosity.ProbeSpacing": 4}
OFF = {"ShowFlag.PointLights": 0, "ShowFlag.SpotLights": 0, "ShowFlag.RectLights": 0}; V = dict(day=OFF, all={}, mega={"r.MegaLights.EnableForProject": 1}, nogi={"r.Lumen.DiffuseIndirect.Allow": 0}, fine={**OFF, "r.Lumen.ScreenProbeGather.DownsampleFactor": 8, "r.LumenScene.Radiosity.ProbeSpacing": 2}); out = []
for s in sh:
    if s["name"] == "w_0": out.append({**s, "cmds": [f"{k} {v}" for k, v in K.items()]}); continue
    for v, d in V.items():
        if v in ("day", "all") or s["name"] in ("back", "low"): out.append({**s, "name": s["name"] + "_" + v, "cmds": [f"{k} {x}" for k, x in {**K, **d}.items()]})
json.dump(dict(out=R + "checks/LIGHT/ref_ue", settle=160, measure=24, profile=True, shots=out), open(R + "world/src/LIGHT/ue_grocer.json", "w"), indent=0); print(len(out), "for Unreal")
