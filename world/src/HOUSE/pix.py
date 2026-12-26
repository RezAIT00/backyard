"""pix.py SHOTS.json NAME AREA x,y [x,y ...]   which face is behind a pixel of a picture (1600 x 900 or whatever the shot was): mesh, part, slot, place, patch in the baked sheet and the colour there. Reads the exports, no Blender, no game"""
import sys, json, os, cv2, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R = "C:/Backyard"; S = np.array([.01, -.01, .01]); W, H = (int(v) for v in os.environ.get("WH", "1600x900").split("x"))
f, nm, A = sys.argv[1:4]; c = next(s for s in json.load(open(f))["shots"] if s["name"] == nm); o = np.array(c["pos"], float); F = np.array(c["fwd"], float); F /= np.linalg.norm(F); r = np.cross(F, c["up"]); r /= np.linalg.norm(r); u = np.cross(r, F); t = np.tan(np.radians(c["hfov"]) / 2)
rays = [(p, F + r * t * (2 * (p[0] + .5) / W - 1) - u * t * (2 * (p[1] + .5) - H) / W) for p in [tuple(float(v) for v in a.split(",")) for a in sys.argv[4:]]]; best = {p: [] for p, _ in rays}; J = json.load(open(f"{R}/unreal/export/{A}.json")); b = f"{R}/unreal/export/{A}.bin"
for m in J["meshes"]:
    nv, nt, off = m["nv"], m["nt"], m["off"]; P = np.fromfile(b, np.float32, nv * 3, offset=off).reshape(-1, 3); I = np.fromfile(b, np.int32, nt * 3, offset=off + nv * 12).reshape(-1, 3); q = off + nv * 12 + nt * 12 + nt * 36; U = np.fromfile(b, np.float32, nt * 6, offset=q).reshape(-1, 3, 2); sl = np.fromfile(b, np.int32, nt, offset=q + nt * (24 * m.get("nuv", 1) + 48))
    if "at" not in m: continue
    T = ((P + np.array(m["at"])) * S)[I].astype(float); e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    for p, d in rays:
        h = np.cross(d, e2); a = (e1 * h).sum(1); a[np.abs(a) < 1e-14] = np.nan; s = o - T[:, 0]; x = (s * h).sum(1) / a; q_ = np.cross(s, e1); y = (q_ @ d) / a; z = (e2 * q_).sum(1) / a; k = np.nonzero((x >= -1e-6) & (y >= -1e-6) & (x + y <= 1 + 1e-6) & (z > .01))[0]
        for i in k: best[p].append((z[i], m["name"], int(i), m["slots"][sl[i]], (o + d * z[i]).round(4).tolist(), (U[i, 0] * (1 - x[i] - y[i]) + U[i, 1] * x[i] + U[i, 2] * y[i]), T[i]))
for p, L in best.items():
    print(p)
    for z, n, i, s, w, uv, T in sorted(L, key=lambda q: q[0])[:4]:
        c = ""
        if s[0] == "atlas":
            g = cv2.imread(f"{R}/unreal/export/tex/{s[1]}_base.png"); X, Y = int(uv[0] * g.shape[1]) % g.shape[1], int(uv[1] * g.shape[0]) % g.shape[0]; c = f"pixel {X},{Y} colour {g[Y, X][::-1].tolist()}"
        print("  ", round(z, 3), n, "face", i, s, w, c)
