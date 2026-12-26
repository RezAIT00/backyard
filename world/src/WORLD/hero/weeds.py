"""weeds.py: where plants find a hold in the hero patches: joints of flags, cracks, kerb foot and back -> list for hard.py (world/weeds.json, FLORA plants FL_JOINT from it). (x, y, kind, strength)"""
def points(D, pt, r, np):
    o = []; hw, bk = D["hw"], D["back"]
    def add(u, v, kind, s):
        if 0 < u < D["L"]: p = pt(D["key"], D["s0"] + u, v); o.append((float(p[0]), float(p[1]), kind, float(s)))
    for f in D["flags"]:
        m = f["side"]
        for k in range(r.poisson(1.1 if D["patch"] == "HOME" else .45)): t = r.random(); add(f["u"][0] + r.normal(0, .003), m * (f["v"][0] + t * (f["v"][1] - f["v"][0])), "joint", r.uniform(.25, .9))
        for k in range(r.poisson(.9 if D["patch"] == "HOME" else .5)): add(r.uniform(*f["u"]), m * (f["v"][1] if r.random() < .6 else f["v"][0]), "joint", r.uniform(.3, 1.))
    for k in range(70 if D["patch"] == "HOME" else 46): m = r.choice((-1, 1)); add(r.uniform(0, D["L"]), m * (hw - .012 if r.random() < .55 else hw + .163), "kerb", r.uniform(.25, 1.))
    for m in ("1", "-1"):
        for j in D["kerb"][m]["joints"]: r.random() < .5 and add(j, int(m) * (hw - r.uniform(.0, .25)), "kerb", r.uniform(.4, 1.))
    for c in D["cracks"] + D["flag_cracks"]:
        P, w = np.array(c["p"]), np.array(c["w"]); l = np.hypot(*np.diff(P, axis=0).T).sum(); hot = r.random() < .55
        for k in range(r.poisson(l * (1.5 if hot else .25) * (1. if D["patch"] == "HOME" else .5))): i = int(r.integers(len(P))); abs(P[i, 1]) > 1.2 and add(*P[i], "crack", r.uniform(.2, .8))
    return o
