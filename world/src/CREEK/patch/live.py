"""the exposure of the game's eye (ByEye.cpp) after some minutes in the woods, from what the eye measured in the last run (report.txt "sees"). A camera that was just put there still has half of the open street in its eye.
python live.py  -> checks/CREEK/patch_live.json, same cameras with that ev"""
import json, math, re, sys
C = "C:/Backyard/checks/CREEK/"; J = json.load(open(C + "patch_cams.json")); see = {m[1]: float(m[2]) for m in re.finditer(r"^(\w+) .*sees ([\d.]+)", open(C + "ue/report_auto.txt").read(), re.M)}
X = {n: math.log2(max(s, 1e-4)) for n, s in see.items() if n != "warm"}; P = max(math.log2(.09), sum(X.values()) / len(X)); d = lambda x: .46 * (x - P) if x < P else (x - P) - .5 * math.tanh((x - P) / .9); D = {n: d(x) for n, x in X.items()}; M = sum(D.values()) / len(D)
for s in J["shots"]:
    k = "a_up" if s["name"] == "warm" else s["name"]; U = P + D[k] - .7 * math.tanh(.5 * (D[k] - M) / .7); s["ev"] = round(math.log2(.2 / 1.5) - .9 * (U - math.log2(1.5)), 2)
json.dump(J, open(C + "patch_live.json", "w"), indent=0); print({s["name"]: s["ev"] for s in J["shots"]})
