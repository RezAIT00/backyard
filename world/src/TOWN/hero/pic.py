"""Cycles pictures of a built patch (small memory):  ./bl.sh ../../world/blend/HS_T.blend ../../world/src/TOWN/hero/pic.py grocer cams=across,left s=32 w=1280 h=720 [ctx=1: with SHOPS' inside and the houses opposite, 12 GB more]"""
import sys, os, json, numpy as np; sys.path[:0] = [r"C:/Backyard/world/src/TOWN", r"C:/Backyard/world/src/TOWN/hero"]
from props import *; import kit, cyc; G = plan.surface if hasattr(plan, "surface") else plan.z
src = open(os.path.dirname(os.path.abspath(__file__)) + "/fronts3.py").read(); exec(src[src.index("def link("):src.index("\nexec(open(")])
k = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a); C_ = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/cams.json")); kit.AR = "PIC"; kit.COL["c"] = bpy.context.scene.collection; ground()
if k.get("ctx"): link("GROCER", lambda n: True); link("TOWN", lambda n: n.startswith(("TOWN_bank", "TOWN_bookshop", "TOWN_toys")))
if k.get("noglass"): [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.endswith("_glass") or "_glass" in o.name]
for q in k.get("at", "").split("/"):          # at=name:x:y:z:tx:ty:tz:fov / ...   free cameras in film metres
    if q: n, *v = q.split(":"); v = [float(t) for t in v]; C_[n] = dict(pos=v[:3], to=v[3:6], fov=v[6] if len(v) > 6 else 60); k["cams"] = ",".join(t for t in (k.get("cams", ""), n) if t)
cyc.shoot({n: C_[n] for n in k["cams"].split(",")}, RT + "/checks/TOWN/hs_" + ("ng_" if k.get("noglass") else ""), int(k.get("s", 32)), int(k.get("w", 1280)), int(k.get("h", 720)))
