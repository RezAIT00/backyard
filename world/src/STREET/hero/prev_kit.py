"""C:/Python314/python.exe prev_kit.py OUT.jpg [dir=trial folder] x y z tx ty tz hfov ...   bins and the board fence, side by side, without Blender"""
import sys; H = "C:/Backyard/world/src/STREET"; d = [a[4:] for a in sys.argv if a.startswith("dir=")]; sys.path[:0] = [H + "/hero", H]; import prev, gl; sys.path[:0] = d + [H]; import kits, boards; from mb import *
P = prev.M; P.update(binplast=("STREET/STREET_binplast_base.png", .55, 0, 1, 1.25), plank=("tex/wood_planks_grey_diff_2k.jpg", .8, 0, 1, 2.2), rubber=(None, .8, 0, 1, 1)); import glob, os
if not os.path.exists(prev.A + P["plank"][0]): f = [g for g in glob.glob(prev.A + "**/*wood_planks_grey*", recursive=True) if "dif" in g.lower() or "col" in g.lower()]; print(f[:3]); P["plank"] = (os.path.relpath(f[0], prev.A), .8, 0, 1, 2.2) if f else (None, .8, 0, 1, 1)
W = MB(7); BC = [(.06, .10, .075), (.05, .07, .12), (.13, .13, .13), (.17, .10, .06)]; LC = [None, (.085, .120, .185), (.30, .235, .075), (.050, .115, .068)]
for i in range(4): W.merge(kits.bin_(BC[i], LC[i], s=i), trans(i * .75, 0, 0) @ rotz(.1 * i))
boards.boards(W, (-2.6, 1.2), (2.6, 1.2), 1.70, lambda x, y: 0., (1.02, 1, .96)); v = list(map(float, [a for a in sys.argv[2:] if not a.startswith("dir=")])); gl.draw(prev.batches([W]) + [gl.ground()], [v[i:i + 7] for i in range(0, len(v), 7)], sys.argv[1], cols=2); print(W.tris(), "triangles")
