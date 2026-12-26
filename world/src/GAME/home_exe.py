"""keys for HOME as a finished game -> home_exe.json: menu, places, walk, doors, and running against the edge from every side.   python -P home_exe.py"""
import json, os
C, t = [], 1.0
def c(dt, **k):
    global t; t += dt; C.append(dict(t=round(t, 2), **k))
c(0, shot="01_start.png"); c(.4, key="Down"); c(.2, key="Enter"); c(.9, shot="02_places.png"); c(.3, key="Escape"); c(.5, key="Enter"); c(2.2, shot="03_up.png", say="stood up")
def go(n, x, y, z, yaw, hold, pit=-4, run=1, use=None):
    c(.4, place=[x, y, z, yaw]); c(.3, look=[yaw, pit]); c(1.5, shot=n + "a.png")
    if use: c(.1, key="E"); c(1.6, shot=n + "b.png")
    if run: C.append(dict(t=round(t + .05, 2), key="LeftShift", hold=hold))
    c(.1, key="W", hold=hold); c(hold, shot=n + "z.png", say=n + " end")
go("10_backdoor", .1, -1.6, 0, 88, 2.2, use=1, run=0); go("11_garden", 0, 9, -.2, 90, 3.0)
go("12_frontdoor", 1.2, -7.9, 0, -90, 2.5, use=1, run=0); go("13_sidegate", -6.4, -2, -.2, 90, 2.5, use=1, run=0)
go("20_east", 12, -17.7, -.27, 0, 4); go("21_east_road", 12, -23, -.27, 0, 4); go("22_west", -12, -17.7, -.27, 180, 4); go("23_west_road", -12, -23, -.27, 180, 4)
go("24_corner_se", 14, -24, -.27, -50, 4); go("25_corner_sw", -14, -24, -.27, -130, 4); go("26_s5_side", -7.2, -34, -.3, -90, 3); go("27_s5_door", -1.0, -32.6, -.25, -90, 2, run=0)
go("28_north_e", 12, -14, -.27, 90, 4); go("29_north_w", -12, -14, -.27, 90, 4)
c(.5, key="Escape"); c(.8, shot="40_pause.png"); c(.3, say="end")
json.dump(dict(out="C:/Backyard/checks/GAME/homeexe", cues=C), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "home_exe.json"), "w"), indent=0); print(len(C), "cues,", round(t), "s")
