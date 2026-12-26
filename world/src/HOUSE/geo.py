"""geo.py   reads the exported meshes without Blender. T(name) -> triangles (n,3,3) in film metres, part of each triangle, slot of each. at(name, box) prints the loose parts in a box (x0,x1,y0,y1,z0,z1)"""
import json, os, sys, numpy as np
R = "C:/Backyard"; sys.path.insert(0, R + "/world/src/WORLD/inspect"); from load import comps
S = np.array([.01, -.01, .01])
def T(n, area=None):
    a = area or n.split("_")[0]; J = json.load(open(f"{R}/unreal/export/{a}.json")); r = next(m for m in J["meshes"] if m["name"] == n); b = f"{R}/unreal/export/{a}.bin"; nv, nt = r["nv"], r["nt"]
    P = np.fromfile(b, np.float32, nv * 3, offset=r["off"]).reshape(-1, 3); I = np.fromfile(b, np.int32, nt * 3, offset=r["off"] + nv * 12).reshape(-1, 3); sl = np.fromfile(b, np.int32, nt, offset=r["off"] + nv * 12 + nt * (12 + 36 + 24 * r.get("nuv", 1) + 48)); k = (I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2]); I = I[k]
    M = [np.eye(4)[:3]] if "at" in r else np.fromfile(f"{R}/unreal/export/{n}.inst", np.float32).reshape(-1, 4, 4)[:, :3].astype(float); c, *_ = comps(P, I)
    if "at" in r: return (P[I] + np.array(r["at"])) * S, c, sl[k]
    m = M[0]; return (P[I] @ m[:, :3].T + m[:, 3]) * S, c, sl[k]
def at(n, b=None, top=40, area=None):
    t, c, s = T(n, area); lo, hi = t.min(1), t.max(1); q = np.arange(c.max() + 1); L = np.full((len(q), 3), 1e9); H = -L; np.minimum.at(L, c, lo); np.maximum.at(H, c, hi); m = np.ones(len(q), bool)
    if b: m = (H[:, 0] > b[0]) & (L[:, 0] < b[1]) & (H[:, 1] > b[2]) & (L[:, 1] < b[3]) & (H[:, 2] > b[4]) & (L[:, 2] < b[5])
    print(n, "parts", len(q), "in box", m.sum(), "all", t.min((0, 1)).round(3), t.max((0, 1)).round(3)); nn = np.bincount(c)
    for i in q[m][:top]: print("  ", i, "tris", nn[i], "slot", s[c == i][0], L[i].round(3), H[i].round(3))
