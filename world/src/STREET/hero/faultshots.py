"""python faultshots.py PRE PATCH NUMBERS...   -> hero/ue_PRE.json with WORLD's own cameras for these faults (+ my standard views with HOME), to compare before a fault is reported as done"""
import json, os, sys, subprocess; ROOT = "C:/Backyard"; I = ROOT + "/checks/WORLD/inspect"; H = ROOT + "/world/src/STREET/hero"; pre, patch, N = sys.argv[1], sys.argv[2], set(map(int, sys.argv[3:])); B = json.load(open(f"{I}/book_{patch}.json")); S = []
XT = {70: ["hh1/w060.jpg", "ha4/n060.jpg"], 73: ["hh1/w055.jpg"], 75: ["hh1/w056.jpg"], 76: ["hb2/p029.jpg"]}      # newer faults have no "src" in the book: WORLD's nearest cameras
for v in (B if isinstance(B, list) else B.get("faults", B)):
    v = B[v] if isinstance(v, str) else v
    if v["n"] in N:
      for k, src in enumerate([v["src"]] if "src" in v else XT.get(v["n"], [])):
        d, f = src.split("/"); q = [s for s in json.load(open(f"{I}/shots_{d}.json"))["shots"] if s["name"] == f[:-4]]; S += [dict(s, name=f"{pre}_{v['n']}" + "bcd"[k - 1] * (k > 0)) for s in q[:1]]; print(v["n"], src, "found" if q else "NO CAMERA")
f = f"{H}/ue_{pre}.json"
if patch == "HOME": subprocess.run([sys.executable, H + "/shots.py", pre], check=True); J = json.load(open(f)); J["shots"] = [J["shots"][0]] + S + J["shots"][1:]
else: J = dict(out=ROOT + "/checks/STREET/hero/ue", settle=240, measure=20, shots=[dict(S[0], name="_warm")] + S)
json.dump(J, open(f, "w"), indent=1); print(len(J["shots"]), "shots")
