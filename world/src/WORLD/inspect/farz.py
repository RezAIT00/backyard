"""farz.py PATCH x0,y0,z0,x1,y1,z1 [tol=.002]    doubled faces OUTSIDE the patch box that somebody sees from the walk (film s4: a shop window 60 m down Main Street changed its picture with every frame; the scan only covers the box). Eyes = floor of the last whole scan, 1.65 m, any distance up to 160 m. Prints the list. Start with $Y, box small enough for the memory (a house: seconds)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import load, checks as C
P = sys.argv[1]; b = [float(x) for x in sys.argv[2].split(",")]; tol = float(next((x[4:] for x in sys.argv if x.startswith("tol=")), .002))
W, t = load.load(P, (b[:3], b[3:])); s = C.Scene(W, t); s.front = 1.
F = np.load(f"{load.ROOT}/checks/WORLD/inspect/{P}_floor.npy"); r = np.random.default_rng(1); F = F[r.permutation(len(F))[:1500]]; E = F + [0, 0, 1.65]; s.eyes = E
v0 = C.visible; C.visible = lambda s, P, eyes, n=10, far=7., nrm=None: v0(s, P, eyes, n, 160., None)
R = C.zfight(s, E, tol); R.sort(key=lambda r: -r["cm2"])
for i, r in enumerate(R[:60]): print(f"{i:3d} at {r['at'][0]:8.2f} {r['at'][1]:8.2f} {r['at'][2]:6.2f}  size {' x '.join(f'{x:.2f}' for x in r['size'])}  gap {r['gap'] * 1000:4.1f} mm  {r['cm2']:7.0f} cm2  {r['a']} [{r.get('mat', '')}] / {r['b']} {r.get('matb', '')}  {r['look']}")
print(len(R), "pairs")
