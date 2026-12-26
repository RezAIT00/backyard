"""One camera per finding: from walkable ground, free line to the spot, near, looking at it. inspect_patch.py writes it into the list (r["cam"]); pictures of chosen findings: cams.py PATCH KIND NAME 0,3,7-12 [ev=-2.4]   -> shots_NAME.json, then shoot.sh PATCH NAME"""
import sys, os, json, re, numpy as np
ROOT = "C:/Backyard"; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); OUT = ROOT + "/checks/WORLD/inspect"
def cameras(s, floor, targets, name, ev, out, near=.55, w=.8):
    """targets: list of (label, point, size, normal or None)"""
    rng = np.random.default_rng(5); E = np.concatenate([floor + [0, 0, h] for h in (.35, .8, 1.2, 1.65)]); S = []
    for lab, p, size, n in targets:
        p = np.asarray(p, float); want = max(near, size * 1.1); d = E - p; L = np.linalg.norm(d, axis=1); k = np.nonzero((L > want * .7) & (L < want + 2.5))[0]
        if not len(k): k = np.argsort(L)[:300]
        k = k[rng.permutation(len(k))[:1500]]; u = d[k] / L[k][:, None]; q = np.tile(p, (len(k), 1)) + u * .004; h, *_ = s.t.ray(q, u, L[k] - .02, skip=s.gl); free = ~np.isfinite(h); c = -abs(L[k] - want) - .25 * abs(d[k][:, 2] / L[k])
        if n is not None: c = c + .7 * abs(u @ np.asarray(n, float))
        c = np.where(free, c, c - 10); i = k[np.argmax(c)]; e = E[i]; f = p - e; f /= np.linalg.norm(f); S.append(dict(name=lab, pos=[round(float(x), 3) for x in e], fwd=[round(float(x), 4) for x in f], up=[0, 0, 1], hfov=float(np.clip(np.degrees(2 * np.arctan(max(size, .25) * 1.1 / np.linalg.norm(p - e))), 28, 75)), **({} if ev is None else {'ev': ev}), free=bool(free.any()), target=[float(x) for x in p]))
    if name is None: return S
    json.dump(dict(out=out, settle=110, measure=5, shots=S), open(f"{OUT}/shots_{name}.json", "w")); return S

def indoor(p): return (-5.6 < p[0] < 4.5 and -9.4 < p[1] < 0) or (103.5 < p[0] < 128.5 and -305 < p[1] < -290.2)

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if "=" not in x]; kv = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x); S = []
    for q in a[3].split(","):
        u = q.split("-"); K, u0 = (u[0][0], u[0][1:]) if u[0][0].isalpha() else ("", u[0]); kind = dict(f="float", z="zfight", p="poke", h="holes").get(K, a[1]); R = json.load(open(f"{OUT}/{a[0]}_{kind}.json"))
        for i in range(int(u0), int(u[-1].lstrip("fzph")) + 1):
            if "cam" not in R[i]: print("no camera", K + str(i)); continue
            c = dict(R[i]["cam"]); c["name"] = f"{kind[0]}{i:03d}"; c.pop("target", None)
            if "ev" in kv and (kv["ev"] != "auto" or not indoor(c["pos"])): c["ev"] = -2.4 if kv["ev"] == "auto" else float(kv["ev"])   # auto: outdoors -2.4, in a room the eye of the game decides
            S.append(c)
    json.dump(dict(out=f"{OUT}/{a[2]}", settle=110, measure=5, shots=S), open(f"{OUT}/shots_{a[2]}.json", "w")); print(len(S), "cameras,", sum(not x["free"] for x in S), "without a free line")
