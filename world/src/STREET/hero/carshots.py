"""C:/Python314/python.exe carshots.py PRE [view ...]   -> hero/ue_PRE.json: the parked cars at 1 m and from the street, for ./hero.sh STORE; pictures land in checks/STREET/cars/ue/PRE_view.png"""
import cars_store as C, importlib, json, os, sys; import numpy as np
V = dict(  # car, eye, target (car's own frame: nose -y, pavement side -x), hfov
 s60_a=("sedan60", (3.0, -4.0, 1.68), (0, -.3, .62), 60), s60_dent=("sedan60", (-2.05, .55, 1.55), (-.9, .80, .72), 62), s60_wheel=("sedan60", (-1.9, -2.2, 1.15), (-.85, -1.45, .36), 50), s60_win=("sedan60", (-1.95, .1, 1.55), (0, -.25, .92), 62), s60_road=("sedan60", (3.2, 3.6, 1.68), (0, .4, .6), 60),
 s80_a=("sedan80", (-3.0, 4.1, 1.68), (0, .4, .66), 60), s80_front=("sedan80", (-.9, -3.75, 1.5), (-.2, -2.3, .60), 62), s80_side=("sedan80", (-2.05, .1, 1.6), (-.85, .1, .80), 66), s80_tail=("sedan80", (-.8, 3.8, 1.4), (-.35, 2.4, .62), 60),
 van_a=("van", (3.2, -4.6, 1.68), (0, -.4, .88), 62), van_door=("van", (-2.2, .5, 1.6), (-1., .5, 1.0), 66), van_tail=("van", (.9, 4.7, 1.62), (-.2, 2.5, .95), 62),
 pu_a=("pickup", (3.1, -4.0, 1.68), (0, -.4, .78), 58), pu_front=("pickup", (-.9, -3.6, 1.5), (-.3, -2.3, .72), 60), pu_bed=("pickup", (-2.3, 3.3, 1.75), (0, 1.3, .72), 64), pu_door=("pickup", (-2.1, -.4, 1.6), (-.9, -.3, 1.0), 66))
P = {n: C.place(u, sd, g, cr, importlib.import_module(m).WH0)[0] for n, m, u, sd, g, cr in C.CARS}; O = C.ROOT + "/checks/STREET/cars/ue"; os.makedirs(O, exist_ok=True)
def cam(n, e, t, hf, ev=-2.4): d = np.array(t) - e; d = d / np.linalg.norm(d); return dict(name=n, pos=[round(float(q), 3) for q in e], fwd=[round(float(q), 5) for q in d], up=[0, 0, 1], hfov=hf, ev=ev)
pre, W = sys.argv[1], sys.argv[2:]; S = [cam(f"{pre}_{k}", (P[c] @ [*e, 1])[:3], (P[c] @ [*t, 1])[:3], h) for k, (c, e, t, h) in V.items() if not W or k in W]
S += [dict(q, name=f"{pre}_{q['name']}", ev=-2.4) for q in json.load(open(C.ROOT + "/board/hero/STORE.json"))["shots"] if q["name"] in ("street_w", "street_e", "front", "road", "kerb") and (not W or q["name"] in W)]
json.dump(dict(out=O, settle=240, measure=20, shots=[dict(S[0], name="_warm")] + S), open(f"{C.ROOT}/world/src/STREET/hero/ue_{pre}.json", "w"), indent=1); print(len(S), "views")
