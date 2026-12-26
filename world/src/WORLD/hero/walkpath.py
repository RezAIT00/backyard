"""walkpath.py: a zigzag over both patches (pavement, kerb, gutter, road, other side, back) for unreal/tools/walk.sh check -> checks/WORLD/hero/walk_STORE.json, walk_HOME.json"""
import sys, os, json; HH = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HH)); from shapes import *
for P in ("STORE", "HOME"):
    D = json.load(open(f"{HH}/layout_{P}.json")); b, hw = D["back"], D["hw"]; w = (hw + b) / 2 if P == "STORE" else (D["verge_end"] + b) / 2; Q = []
    for i, u in enumerate(np.arange(1.5, 43, 5.2)): s = 1 if i % 2 == 0 else -1; Q += [(u, s * w), (u + 2.6, s * w), (u + 3.6, s * (hw + .3)), (u + 4.4, 0)]
    Q += [(42.5, -.5), (42.5, 2.), (22, 2.2), (1.5, 1.4)]; q = pt(D["key"], D["s0"] + np.array([a for a, _ in Q]), np.array([c for _, c in Q])); z = plan.z(*q.T); json.dump(dict(path=np.round(np.c_[q, z], 3).tolist()), open(f"C:/Backyard/checks/WORLD/hero/walk_{P}.json", "w")); print(P, len(Q))
