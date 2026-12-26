"""python tests.py look|plot   small flat plantings for pictures and for the frame-time table (Test_ maps, z = 0)"""
import sys, numpy as np, scatter, json, os
scatter.ground = lambda x, y: np.zeros(np.shape(x)); scatter.normal = lambda x, y, e=.35: np.tile([0., 0, 1], (len(x), 1)); scatter._M.update(D=np.full((scatter.H, scatter.W), 50., "f4"), nt=np.zeros((scatter.H, scatter.W), np.uint8)); L = scatter.lib(); sq = lambda a, cx=0, cy=0: [(cx - a, cy - a), (cx + a, cy - a), (cx + a, cy + a), (cx - a, cy + a)]
def shots(name, S, settle=240, measure=60): json.dump(dict(out=scatter.ROOT + "/checks/FLORA/" + name, settle=settle, measure=measure, shots=[dict(name=n, pos=p, fwd=f, up=[0, 0, 1], hfov=h, ev=-2.6) for n, p, f, h in [('warm',) + S[0][1:]] + S]), open(f"{scatter.ROOT}/world/src/FLORA/shots_{name}.json", "w"), indent=1)
a = sys.argv[1]
if a == "look":
    P = scatter.Planting("FLLOOK", 2); P.lawn(sq(9), "mown", rim=False); P.lawn([(-9, 9), (9, 9), (9, 14), (-9, 14)], "wild", rim=False); P.lawn([(9, -9), (17, -9), (17, 14), (9, 14)], "meadow", rim=False); T = sorted(n for n in L if n.startswith("T_") and os.path.exists(scatter.ROOT + f"/unreal/Backyard/Content/FLORA/Meshes/{n}.uasset"))
    for i, t in enumerate(T): P.put(t, -30 + 11 * (i % 6), 24 + 13 * (i // 6), rz=0.)
    P.put("T_maple_a", 0, 3.5, rz=1.); P.save(); shots("look", [("stand", [0, -6, 1.68], [0, 1, .10], 78), ("down", [-2, -4, 1.68], [.2, .6, -1], 78), ("up", [.9, 2.2, 1.68], [-.12, .35, 1], 78), ("grass_low", [-4, -4, .35], [.3, 1, -.05], 60), ("row", [0, -14, 1.68], [0, 1, .12], 78), ("trunk", [1.2, 1.9, 1.5], [-.6, .8, -.35], 60)])
if a == "plot":      # one plot of 100 x 100 m per variant: lawn only, lawn + trees; more = python tests.py plot wood|lawn|both
    k = sys.argv[2]; P = scatter.Planting("FLPLOT" + k, 3); 
    if k in ("lawn", "both"): P.lawn(sq(50), "mown", rim=False)
    if k in ("wood", "both"): P.scatter({t: 1 for t in ("maple", "birch", "oak", "linden", "spruce")} if "oak" in L else "maple", sq(50), spacing=6.2, clump=.25)
    P.save(); shots("plot" + k, [("edge", [0, -52, 1.68], [0, 1, 0], 78), ("mid", [0, 0, 1.68], [.5, 1, .05], 78), ("above", [0, -60, 14], [0, 1, -.25], 78)])
