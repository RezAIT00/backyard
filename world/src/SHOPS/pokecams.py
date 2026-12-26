"""python pokecams.py    the inspector's own cameras for the worst places where two different goods of the grocer stand in each other -> poke.json (pictures in checks/SHOPS/poke)"""
import json, re, math, os
R = "C:/Backyard"; L = json.load(open(R + "/checks/WORLD/inspect/STORE_poke.json")); d = json.load(open("proof3.json")); seen, S = [], []
skip = re.compile("shelves_G._p0.*shelves|walls|tinpanel|counter_p|lamps|plant_|hand_truck|strips|telephone|stool|carriers|pipes|clutter|pk_cream|backwall_p.*backwall")
for r in L:
    a, b = r["a"].split(":")[-1], r["b"].split(":")[-1]
    if not (r["a"].startswith("GROCER") and r["b"].startswith("GROCER")) or skip.search(a + " " + b) or r["gap"] < .012 or "cam" not in r: continue
    if any(math.dist(p, r["at"]) < .25 for p in seen): continue
    seen.append(r["at"]); c = r["cam"]; S.append(dict(name=f"k{len(S):02d}", pos=[round(x, 4) for x in c["pos"]], fwd=c["fwd"], up=[0, 0, 1], hfov=min(c["hfov"], 50))); print(S[-1]["name"], round(r["gap"] * 1000), "mm", a, "/", b, [round(x, 2) for x in r["at"]])
    if len(S) == 40: break
d["shots"] = [dict(S[0], name="_warm")] + S; d["out"] = R + "/checks/SHOPS/poke"; os.makedirs(d["out"], exist_ok=True); json.dump(d, open("poke.json", "w"), indent=1)
