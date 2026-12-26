"""all pictures I need in ONE request (one turn at the picture game instead of three): faults, close looks, then the patch with the eye measured last time (patch_live.json of live.py) -> checks/CREEK/all_cams.json, pictures in checks/CREEK/ue_a.   python allcams.py [NAME ..]"""
import json, sys
D = "C:/Backyard/checks/CREEK/"; g = lambda f: json.load(open(D + f + ".json"))["shots"]; F, X, L = g("fault_cams"), g("extra_cams"), g("patch_live"); w = sys.argv[1:]
S = [F[0]] + [s for s in F[1:] if s["name"] in ("n01", "n02", "n03", "n09", "n10", "n14")] + X[1:]; l = [dict(s) for s in L if s["name"] != "warm"]; k = next((s.get("cmds") for s in L if s["name"] == "warm"), None)
if k: l[0]["cmds"] = k + l[0].get("cmds", []); l[0]["settle"] = max(300, l[0].get("settle", 0))
S += l; S = [s for s in S if not w or s["name"] in w or s is S[0]]; json.dump(dict(out=D + "ue_a", shots=S), open(D + "all_cams.json", "w")); print(len(S), [s["name"] for s in S]); print({a: b for a, b in l[0].items() if a not in ("pos", "fwd", "up")})
