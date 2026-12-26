"""streetwin.py [OUT.json]    every window of the street houses that has a room behind it, in the order of the walk (plan.LOOP): house, wall, room, how near and how big it gets from the pavement. OUT.json = one camera per house on its best window (shots.sh)"""
import sys, os, pickle, math, json, numpy as np
R = "C:/Backyard"; sys.path[:0] = [R + "/world/src/STREET", R + "/world"]
import lots, plan
PF = next((a[5:] for a in sys.argv if a.startswith("path=")), None)      # path=home_fwd.json: a walk of its own instead of the mile
P = np.array([p[:2] for p in (json.load(open(PF))["path"] if PF else plan.LOOP)], float); P = P if PF else np.vstack([P, P[:1]]); D = np.hypot(*np.diff(P, axis=0).T); S0 = np.concatenate([[0], np.cumsum(D)]); s = np.arange(0, S0[-1], .5); Q = np.stack([np.interp(s, S0, P[:, 0]), np.interp(s, S0, P[:, 1])], 1); Q = Q[(Q[:, 1] < -9.5) | (Q[:, 1] > .2) | (np.abs(Q[:, 0]) > 8.2)]      # not from inside the film house
def windows(id):
    h = pickle.load(open(f"{R}/world/src/STREET/cache/{id}.pkl", "rb")); l = lots.L[id]; t = math.radians(float(l["rz"])); c_, s_ = math.cos(t), math.sin(t); W = lambda x, y: (float(l["x"]) + x * c_ - y * s_, float(l["y"]) + x * s_ + y * c_); G = {}
    for q in h.roomlist or []: G.setdefault(id_(q["ops"]), []).append(q)
    for g in G.values():
        r = (min(q["r"][0] for q in g) - .17, max(q["r"][1] for q in g) + .17, min(q["r"][2] for q in g) - .17, max(q["r"][3] for q in g) + .17)
        for k, A in g[0]["ops"].items():
            for o in A:
                m = o["x"]; x, y, n = {"S": (r[0] + m, r[2], (0, -1)), "N": (r[1] - m, r[3], (0, 1)), "E": (r[1], r[2] + m, (1, 0)), "W": (r[0], r[3] - m, (-1, 0))}[k]
                for q in g:
                    a, b, c, d = q["r"]; e = .3
                    if q["ext"][k] and a - e <= x <= b + e and c - e <= y <= d + e and o["z0"] < q["zc"] and o["z1"] > q["zf"] and not (k in "SN" and not a < x < b) and not (k in "EW" and not c < y < d): yield dict(house=id, wall=k, t=o.get("t"), at=(*W(x, y), h.z0 + (o["z0"] + o["z1"]) / 2), n=(n[0] * c_ - n[1] * s_, n[0] * s_ + n[1] * c_), w=o["w"], h=o["h"], room=q["kind"] or ("front" if q["front"] else "back"), low=q["zf"] < 2.2, size=(round(float(b - a), 1), round(float(d - c), 1)))
id_ = id
def best(w):
    v = Q - np.array(w["at"][:2]); d = np.hypot(*v.T); f = (v @ np.array(w["n"])) / d; a = np.where(f > .1, w["w"] * w["h"] * f / d ** 2, 0); i = int(a.argmax()); return float(a[i]) * 1e4, i, float(d[i]), float(f[i])
if __name__ == "__main__":
    L = []
    for id in lots.L:
        if not os.path.exists(f"{R}/world/src/STREET/cache/{id}.pkl"): continue
        for w in windows(id): a, i, d, f = best(w); w.update(big=a, s=float(s[min(i, len(s) - 1)]), i=i, d=d, f=f); L.append(w)
    B = {}
    for w in L:
        if w["low"]: B.setdefault(w["house"], []).append(w)
    O = []
    for h, A in sorted(B.items(), key=lambda x: max(x[1], key=lambda w: w["big"])["s"]):
        A.sort(key=lambda w: -w["big"]); w = A[0]; print(f"{w['s']:6.0f} m {h:4s} {len(A):2d} windows below, best {w['d']:5.1f} m  size {w['big']:5.1f}  " + ", ".join(f"{x['wall']} {x['room']} {x['w']:.1f}x{x['h']:.1f} {x['d']:.0f} m" for x in A[:4]))
        e = Q[w["i"]]; z = float(plan.surface(*e)) + 1.68; f = np.array([w["at"][0] - e[0], w["at"][1] - e[1], w["at"][2] - z]); O.append(dict(name="w_" + h, pos=[float(e[0]), float(e[1]), z], fwd=(f / np.linalg.norm(f)).tolist(), up=[0, 0, 1], hfov=float(np.degrees(2 * np.arctan(2.2 / w["d"])))))
    print(len(L), "windows,", sum(len(a) for a in B.values()), "below,", round(S0[-1]), "m walk")
    if len(sys.argv) > 1 and "=" not in sys.argv[1]: json.dump(dict(out=R + "/checks/HOUSE/win/now", settle=150, measure=20, shots=O), open(sys.argv[1], "w"), indent=1)
