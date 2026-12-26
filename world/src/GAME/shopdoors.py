"""keys: push against the three shop doors from the pavement for 5 s (E before and in between), pictures and places -> shopdoors_MAP.json.   python -P shopdoors.py Test_HERO_STORE"""
import json, os, sys
M = sys.argv[1]; C, t = [], 1.0
def c(dt, **k):
    global t; t += dt; C.append(dict(t=round(t, 2), **k))
c(.4, key="Enter"); c(2.5, say="stood up")
for n, x, y, z, yaw in (("bookshop", 99.8, -276.2, -5.28, 90), ("cafe", 195.8, -265.5, -5.36, 90), ("hardware", 176.2, -284.3, -5.24, -90)):
    c(.4, place=[x, y, z, yaw]); c(.3, look=[yaw, -4]); c(2.5, shot=n + "_a.png", say=n + " before")
    c(.1, key="W", hold=1.2); c(1.4, shot=n + "_b.png", say=n + " at the door"); c(.1, key="E"); c(.5, shot=n + "_c.png", say=n + " tried")
    c(.05, key="LeftShift", hold=5); c(.05, key="W", hold=5); c(2.5, key="E"); c(2.6, shot=n + "_z.png", say=n + " pushed 5 s")
c(.5, say="end")
O = "C:/Backyard/checks/GAME/shopdoors/" + M; os.makedirs(O, exist_ok=True)
json.dump(dict(out=O, cues=C), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"shopdoors_{M}.json"), "w"), indent=0); print(len(C), "cues,", round(t), "s")
