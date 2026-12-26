"""Measurements of the front and the two side walls, shared by texwall.py and build.py. Every wall has its own flat frame: x along the wall, +y outwards, z up. No bpy.
front: world = (-x, -9.4 - y)     left (x = -5.6): world = (-5.6 - y, x)     right (x = 7.4): world = (7.4 + y, -x)"""
import sys, os, types, numpy as np
ROOT = "C:/Backyard"; SRC = ROOT + "/source-repo/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source"; ASSETS = ROOT + "/scene/backyard-pov-scene/assets"; OUT = ROOT + "/assets/house"
sys.path[:0] = [SRC + "/work/EXTERIOR", SRC + "/core", ROOT + "/world"]
import house as H, plan
CAS, ZB, EXPO = H.CAS, H.ZB, H.EXPO
PX = -1.2                                                                 # middle of the front door
WS, WT = (1.35, 3.05, .62, 2.05), (-2.98, -2.42, 1.30, 2.05)              # study and stair window, same holes as HALL
GAR = (-6.85, -4.35, -.235, 2.08)                                          # garage door
WB = (-3.32, -2.68, 1.22, 2.06)                                           # bathroom window in the left wall
hole = lambda w: (w[0] - CAS + .015, w[1] + CAS - .015, w[2] - .055, w[3] + CAS - .015)
RF, RB = (-9.905, 2.717, -4.5, 4.85), (.505, 2.717, -4.5, 4.85)           # rake soffit lines in world y, z
def rake(y): y = np.asarray(y, float); return np.where(y < -4.5, 2.717 + (y + 9.905) * (4.85 - 2.717) / 5.405, 2.717 + (.505 - y) * (4.85 - 2.717) / 5.005)
def joints(X0, X1, NC, HOLES, seed):
    r = np.random.default_rng(seed); out = []; prev = []
    for i in range(NC):
        for _ in range(60):
            x = X0 + r.uniform(.8, 3.4); js = []
            while x < X1 - .5: js.append(x); x += r.uniform(2.3, 3.66)
            if all(abs(a - b) > .35 for a in js for b in prev) and all(not (h[0] - .12 < a < h[1] + .12 and h[2] < ZB + (i + .5) * EXPO < h[3]) for a in js for h in HOLES): break
        out.append(js); prev = js
    return out
FAR = (99., 9.)
W = {}
def wall(n, X0, X1, NC, MZ1, HOLES, WINS, seed, **k): W[n] = dict(X0=X0, X1=X1, NC=NC, ZT=ZB + NC * EXPO, MZ0=-.06, MZ1=MZ1, HOLES=HOLES, WINS=WINS, JOINTS=joints(X0, X1, NC, HOLES, seed), LIGHTX=99., LIGHTZ=1.83, BIB=FAR, OUTLET=FAR, METER=FAR, DRYER=FAR, seed=seed, top=None, fade=.80, green=0., soil=lambda x: np.ones_like(x), patch=99., **{}) | k
ss = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
wall("front", -7.4, 5.6, 18, 2.72, [(PX - .516, PX + .516, -1., 2.092), (GAR[0] - .10, GAR[1] + .10, -1., GAR[3] + .10), hole(WS), hole(WT)], [WS, WT], 211, LIGHTX=PX + .83, LIGHTZ=1.86, fade=.52, green=.55, soil=lambda x: np.clip(ss(.0, .2, x) + ss(-2.4, -2.6, x) * ss(-4.2, -4.0, x), 0, 1))
wall("left", -9.4, 0., 33, 4.95, [hole(WB)], [WB], 223, top=lambda x: rake(x), BIB=(-7.55, .52), fade=.78)
wall("right", 0., 9.4, 33, 4.95, [], [], 227, top=lambda x: rake(-x), fade=.66, green=.3)
