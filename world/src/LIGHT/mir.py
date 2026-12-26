"""hall mirror (fault HOME 12) -> mir.json; shop glass (fault STORE 35) -> flt_store.json comes from flt.py"""
import json, numpy as np; exec(open("flt.py").read().split("h=g(")[0]); h=g("home_in")
M=dict(base=[],scr=["r.Lumen.Reflections.ScreenTraces 0"],sp=["r.Lumen.Reflections.SpatialReconstruction 0"] if 0 else ["r.Lumen.Reflections.BilateralFilter 0"],rad=["r.Lumen.Reflections.RadianceCache 0"],hit=["r.Lumen.HardwareRayTracing.LightingMode 2"])
out("mir",dict(m19=h["m19"],face=look((1.5,-7.2,1.62),(1.38,-5.8,1.42)),side=look((.7,-6.6,1.62),(1.38,-5.8,1.45))),M)
