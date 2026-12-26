"""shim: FLORA's Unreal script lives in world/src/FLORA/ue_flora.py"""
import sys, os
p = os.path.expanduser("~/demos/backyard-pov/world/src/FLORA/ue_flora.py"); exec(compile(open(p, encoding="utf-8").read(), p, "exec"), dict(__name__="__main__", __file__=p))
