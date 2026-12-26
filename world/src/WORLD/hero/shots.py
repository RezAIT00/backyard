"""shots.py: WORLD's own cameras for both patches at the height of a standing person's eyes (1.62 m) -> shots_STORE.json, shots_HOME.json (for unreal/tools/hero.sh). (u, v) = patch metres, look at (u, v, height over the ground)"""
import sys, os, json, math; HH = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HH)); from shapes import *
def make(P, S):
    D = json.load(open(f"{HH}/layout_{P}.json")); o = []
    def at(u, v, h): q = pt(D["key"], D["s0"] + np.array([u]), np.array([float(v)]))[0]; return np.array([q[0], q[1], float(plan.z(np.array([q[0]]), np.array([q[1]]))[0]) + h])
    for n, a, b, f in S:
        p, t = at(*a), at(*b); d = (t - p) / np.linalg.norm(t - p); o.append(dict(name=n, pos=np.round(p, 3).tolist(), fwd=np.round(d, 5).tolist(), up=[0, 0, 1], hfov=f, ev=-2.6))
    o.insert(0, dict(next(q for q in o if q["name"] == "ahead10"), name="_warm")); json.dump(dict(out=f"C:/Backyard/checks/WORLD/hero/{P}", settle=130, measure=20, shots=o), open(f"{HH}/shots_{P}.json", "w"), indent=1); print(P, len(o))
E_ = 1.62
make("STORE", [("feet", (19.4, 6.35, E_), (20.3, 7.0, 0), 60), ("roadfeet", (17.9, .9, E_), (19.0, 1.45, 0), 60), ("ahead10", (13.0, 7.3, E_), (22.6, 7.0, 0), 72), ("road10", (14.2, -1.6, E_), (24.0, .3, 0), 72), ("gutter", (13.6, 4.6, E_), (15.6, 5.25, 0), 68), ("kerb", (12.5, 4.55, E_), (20.5, 5.3, 0), 66), ("street_w", (8.5, 7.1, E_), (44., 5.2, 1.4), 72), ("street_e", (37., -7.0, E_), (4., -5.4, 1.4), 72), ("lane", (9., 2.2, E_), (40., .8, .9), 72)])
make("HOME", [("feet", (24.5, 5.55, E_), (25.5, 5.9, 0), 60), ("roadfeet", (17.6, 1.9, E_), (18.7, 2.5, 0), 60), ("ahead10", (13.5, 5.6, E_), (23.4, 5.6, 0), 72), ("road10", (12., -.9, E_), (21.8, .6, 0), 72), ("gutter", (15.4, 3.1, E_), (17.3, 3.75, 0), 68), ("kerb", (13.5, 3.0, E_), (21.5, 3.75, 0), 66), ("street_e", (9., 5.6, E_), (44., 4.6, 1.4), 72), ("street_w", (35., -1.2, E_), (0., .2, 1.2), 72), ("lane", (6., 1.6, E_), (40., .6, .9), 72)])
