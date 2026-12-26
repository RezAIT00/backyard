"""camat.py PATCH NAME label:x,y,z,size ...  [ev=-2.4]    a camera for any place (film metres) that a person can really stand at, with a free line, -> shots_NAME.json, then shoot.sh PATCH NAME. For findings beyond number 500 of a list and for places in mails.  Start with $Y"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import load, checks as C, cams
P, N, *A = sys.argv[1:]; ev = [float(a[3:]) for a in A if a.startswith("ev=")]; T = []
for a in A:
    if a.startswith("ev="): continue
    l, q = a.split(":"); v = [float(x) for x in q.split(",")]; T.append((l, v[:3], v[3] if len(v) > 3 else .35, None))
FF = f"{cams.OUT}/{P}_floor.npy"; F = np.load(FF) if os.path.exists(FF) else None
if F is None: sys.exit("no floor file " + FF)
S = []
for q in T:                                                                # only 3.5 m round each place: the whole patch needs 9 GB
    p = np.array(q[1]); W, t = load.load(P, (p - [3.5, 3.5, 3], p + [3.5, 3.5, 3]), say=lambda *a, **k: None); k = np.abs(F[:, :2] - p[:2]).max(1) < 3.3; S += cams.cameras(C.Scene(W, t), F[k] if k.any() else F, [q], None, None, None)
for c in S:
    c.pop("target", None)
    if not cams.indoor(c["pos"]) and P == "STORE": c["ev"] = ev[0] if ev else -2.4
json.dump(dict(out=f"{cams.OUT}/{N}", settle=110, measure=5, shots=S), open(f"{cams.OUT}/shots_{N}.json", "w")); print([(c["name"], c["free"]) for c in S])
