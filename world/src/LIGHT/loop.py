"""Measuring points on the walk: loop_a.json (walking direction) and loop_b.json (looking back), eye 1.68 m, 78 degrees, plus the house and the yard.   python loop.py [n]"""
import sys, json, math; sys.path.insert(0, "C:/Backyard/world"); import plan, numpy as np
R = "C:/Backyard/"; n = int(sys.argv[1]) if len(sys.argv) > 1 else 26; P = np.array(plan.LOOP, float); S = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); L = S[-1]
at = lambda s: np.array([np.interp(s % L, S, P[:, 0]), np.interp(s % L, S, P[:, 1])]); A, B = [], []
def h(p):
    v = plan.surface(*p); return float(v[0] if isinstance(v, (tuple, list)) else v) + 1.68
for i in range(n):
    s = L * (i + .25) / n; p = at(s); d = at(s + 9) - at(s - 1); d /= np.hypot(*d); z = h(p)
    for k, T, nm in ((1, A, "a"), (-1, B, "b")): T.append(dict(name=f"{nm}{i:02d}_{int(s):04d}m", pos=[round(float(p[0]), 2), round(float(p[1]), 2), round(z, 2)], fwd=[float(d[0] * k), float(d[1] * k), -.03], up=[0, 0, 1], hfov=78.))
for nm, T in (("a", A), ("b", B)): json.dump(dict(out=R + "checks/LIGHT/loop_" + nm, settle=120, measure=24, profile=True, shots=T), open(R + f"world/src/LIGHT/loop_{nm}.json", "w"), indent=0)
print("loop", round(L), "m", len(A), "points each way", A[0]["pos"], A[n // 2]["pos"])
