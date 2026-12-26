"""again.py OUT.json [numbers]   WORLD's own camera for each of my open HOME faults (reads checks/WORLD/inspect only) -> shots into checks/HOUSE/ue3 as q004.png ..."""
import sys, json
R = "C:/Backyard/"; O = R + "checks/WORLD/inspect/"; B = json.load(open(O + "book_HOME.json", encoding="utf8")); N = [int(x) for x in sys.argv[2:]]; S = []; H = None
for x in B:
    if not (x["n"] in N if N else x["owner"] == "HOUSE" and x["state"] in ("open", "back")): continue
    if not x.get("src"): print("no camera", x["n"], x["at"]); continue
    d, f = x["src"].split("/"); s = json.load(open(f"{O}shots_{d}.json", encoding="utf8")); h = [y for y in s["shots"] if y["name"] == f[:-4]]
    if not h: print("no shot", x["n"], x["src"]); continue
    H = H or {k: v for k, v in s.items() if k not in ("shots", "ev", "out")}; e = s.get("ev"); S.append(dict(h[0], name=f"q{x['n']:03d}", **({"ev": e} if e is not None and "ev" not in h[0] else {}))); print(x["n"], x["state"], x["src"], [round(v, 2) for v in h[0]["pos"]], h[0].get("hfov"), h[0].get("ev", e), "|", x.get("note", ""))
json.dump(dict(H, out=R + "checks/HOUSE/ue3", shots=S), open(R + "world/src/HOUSE/" + sys.argv[1], "w", encoding="utf8"), indent=0); print(H, len(S))
