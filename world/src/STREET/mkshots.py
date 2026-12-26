"""mkshots.py NAME spec...   spec = label:x,y,lookx,looky[,pitch]   eye at 1.68 m above the ground. writes shots_NAME.json"""
import sys, json, math, os; sys.path.insert(0, r"C:/Backyard/world"); import plan
R = "C:/Backyard"; n = sys.argv[1]; S = []
for a in sys.argv[2:]:
    k, v = a.split(":"); v = list(map(float, v.split(","))); x, y, X, Y = v[:4]; p = v[4] if len(v) > 4 else 0.; d = math.hypot(X - x, Y - y); S.append(dict(name=k, pos=[x, y, float(plan.z(x, y)) + 1.68], fwd=[(X - x) / d, (Y - y) / d, p], up=[0, 0, 1], hfov=v[5] if len(v) > 5 else 78, ev=-2.6))
os.makedirs(R + "/checks/STREET/" + n, exist_ok=True); json.dump(dict(out=R + "/checks/STREET/" + n, settle=240, measure=60, shots=[dict(S[0], name="warm")] + S), open(os.path.dirname(os.path.abspath(__file__)) + f"/shots_{n}.json", "w"))
