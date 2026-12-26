"""hand.py NAME [ev=-2.4] shot:ex,ey,ez:tx,ty,tz[:hfov] ...    cameras set by hand (eye : target, film metres) -> shots_NAME.json, then shoot.sh PATCH NAME"""
import sys, json, numpy as np
O = "C:/Backyard/checks/WORLD/inspect"; n = sys.argv[1]; ev = [float(a[3:]) for a in sys.argv[2:] if a.startswith("ev=")]; S = []
for a in sys.argv[2:]:
    if a.startswith("ev="): continue
    q = a.split(":"); e, t = (np.array([float(x) for x in s.split(",")]) for s in q[1:3]); f = t - e; f /= np.linalg.norm(f); S.append(dict(name=q[0], pos=[round(float(x), 4) for x in e], fwd=[round(float(x), 5) for x in f], up=[0, 0, 1], hfov=float(q[3]) if len(q) > 3 else 60, **({"ev": ev[0]} if ev else {})))
json.dump(dict(out=f"{O}/{n}", settle=110, measure=5, shots=S), open(f"{O}/shots_{n}.json", "w")); print(n, len(S))
