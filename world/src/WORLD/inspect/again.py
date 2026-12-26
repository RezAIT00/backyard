"""again.py PATCH 12,13|all NAME [ev=..]   the same pictures again for the given numbers: shots_NAME.json with one camera per number, named n012. The camera is found by comparing the "before" picture with all sets"""
import sys, cv2, glob, json, os, numpy as np
ROOT = "C:/Backyard"; O = ROOT + "/checks/WORLD/inspect"; B = ROOT + "/board/faults/"; p, N, name = sys.argv[1:4]; bf = f"{O}/book_{p}.json"; L = json.load(open(bf, encoding="utf-8")); T = lambda f: cv2.resize(cv2.imread(f), (64, 36), interpolation=cv2.INTER_AREA).astype(np.float32)
W = [x for x in L if x["pic"] and (N == "all" and x["state"] in ("open", "back") or N != "all" and x["n"] in [int(i) for i in N.split(",")])]
if any("src" not in x for x in W):
    F = [f.replace("\\", "/") for e in ("jpg", "png") for f in glob.glob(f"{O}/*/*.{e}") if "/s/" not in f.replace("\\", "/")]; S = np.stack([T(f) for f in F])
    for x in L:
        if x["pic"] and "src" not in x:
            d = np.abs(S - T(B + x["pic"])).mean((1, 2, 3)); i = int(d.argmin()); x["src"] = F[i][len(O) + 1:] if d[i] < 2.5 else ""
            if d[i] >= 2.5: print("no camera for", x["n"], round(float(d[i]), 1), F[i][len(O) + 1:])
    json.dump(L, open(bf, "w", encoding="utf-8"), indent=0)
R = []
for x in W:
    if not x["src"]: print("no src", x["n"]); continue
    d, f = x["src"].split("/"); g = f"{O}/shots_{d}.json"; g = g if os.path.exists(g) else f"{ROOT}/checks/WORLD/hero/{d}_{p}.json"
    if not os.path.exists(g): print("list gone", x["n"], x["src"]); continue
    s = json.load(open(g)); H = {k: v for k, v in s.items() if k != "shots"} if "H" not in globals() else H; e = s.get("ev"); s = s["shots"]; h = [y for y in s if y["name"] == f[:-4]]
    if not h: print("no shot", x["n"], x["src"]); continue
    R.append(dict(h[0], name=f"n{x['n']:03d}", **({"ev": e} if e is not None and "ev" not in h[0] else {}))); print(x["n"], x["src"], end="; ")
ev = [a[3:] for a in sys.argv[4:] if a.startswith("ev=")]; J = dict(H); J["out"] = f"{O}/{name}"; J["shots"] = R; json.dump(J, open(f"{O}/shots_{name}.json", "w"), indent=0); print("\n", len(R), "cameras")
