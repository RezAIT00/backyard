"""cams.json -> a shots file for unreal/tools/shots.sh:  python shots.py OUT.json name [name ...]"""
import sys, json; sys.path.insert(0, r"C:/Backyard/world"); import plan; J = json.load(open(__file__.replace("shots.py", "cams.json"))); S = []
for k in sys.argv[2:] or J:
    c = J[k]; p = c.get("pos") or [*c["eye"], round(plan.z(*c["eye"]) + c.get("h", 1.68), 3)]; f = [b - a for a, b in zip(p, c["to"])]; d = dict(name=k, pos=p, fwd=f, up=[0, 0, 1], hfov=c.get("fov", 78))
    if "uev" in c: d["ev"] = c["uev"]
    S.append(d)
S = [dict(S[0], name="warm")] + S
json.dump(dict(out="C:/Backyard/checks/TOWN/ue", settle=240, measure=40, shots=S), open(sys.argv[1], "w"), indent=1)
