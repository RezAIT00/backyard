"""face.py STORE|HOME eye.csv [r=.14]     what does the face pass through on a walk? eye.csv comes from walk.sh (OUT folder). Reads the exports like inspect.sh (WORLD's library), doors stand closed there: their own parts (world/doors/*.json) are left out. Run: ./face.sh STORE path/eye.csv      GAME"""
import sys, os, json, glob, numpy as np
ROOT = "C:/Backyard"; sys.path.insert(0, ROOT + "/world/src/WORLD/inspect"); import load
P, f = sys.argv[1:3]; R = float(sys.argv[3][2:]) if len(sys.argv) > 3 else .14; E = np.genfromtxt(f, delimiter=",", names=True); X = np.c_[E["x"], E["y"], E["z"]]; tm = np.cumsum(E["dt"]); X = X[np.isfinite(X).all(1)]
own = set()
for q in glob.glob(ROOT + "/world/doors/*.json"):
    for d in json.load(open(q, encoding="utf-8")).get("doors", []): own |= {n.lower() for n in d.get("parts", [])} | {n.lower() for h in d.get("handles", []) for n in h.get("parts", [])}
W, t = load.load(P, (X.min(0) - .6, X.max(0) + .6)); g = np.array([(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if a or b or c], float); g /= np.linalg.norm(g, axis=1)[:, None]
O = np.repeat(X, len(g), 0); h, tri, ins = t.ray(O, np.tile(g, (len(X), 1)), R); s = np.diff(X, axis=0); L = np.linalg.norm(s, axis=1); h2, t2, i2 = t.ray(X[:-1], s / np.maximum(L, 1e-6)[:, None], np.maximum(L, 1e-4))
hit = {}
for d, i, k, through in [(d, i, k // len(g), 0) for k, (d, i) in enumerate(zip(h, ins)) if np.isfinite(d)] + [(0., i, k, 1) for k, (d, i) in enumerate(zip(h2, i2)) if np.isfinite(d)]:
    m = int(t.tmesh[i]); n = W["names"][m]
    if n.lower() in own: continue
    H = hit.setdefault((W["area"][m], n), dict(near=9., t0=1e9, t1=0., thr=0, at=None, slot="|".join(str(x[-1]) for x in W["slots"][m])[:60])); H["thr"] += through; H["t0"] = min(H["t0"], tm[k]); H["t1"] = max(H["t1"], tm[k])
    if d <= H["near"]: H["near"] = float(d); H["at"] = X[k].round(2).tolist()
print(f"{P}: {len(hit)} things come nearer than {R * 100:.0f} cm to the eye")
for (a, n), H in sorted(hit.items(), key=lambda q: (-q[1]["thr"], q[1]["near"])): print(f"  {'THROUGH' if H['thr'] else 'near   '} {H['near'] * 100:4.0f} cm  {H['t0']:6.2f} to {H['t1']:6.2f} s  at {H['at']}  {a} {n}  [{H['slot']}]")
