"""the new house S5 in lots.json and plants.json (FLORA grows lawn and beds from them). lots.py writes the old S5 again: run this after it.   python hero/lotpatch.py"""
import json, math, os; S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; rd = lambda f: json.load(open(S + f, encoding="utf-8")); wr = lambda f, J: json.dump(J, open(S + f, "w", encoding="utf-8"))
me = lambda q: isinstance(q, dict) and str(q.get("id", "")).startswith("S5"); box = lambda x0, y0, x1, y1: [[x1, y1], [x0, y1], [x0, y0], [x1, y0]]
J = rd("lots.json")
for h in J["houses"]:
    if h["id"] == "S5": h.update(w=8.8, d=7.6, kind="cape", fence="board", st=1.5)
for d in J["drives"]:
    if d["id"] == "S5": d.update(surface="concrete", reach=11.65, poly=box(-10.4, -41.2, -7.6, -29.55))
for p in J["paths"]:
    if p["id"] == "S5": p.update(width=1.0, line=[[-1.1, -33.5], [-1.1, -29.55]])
J["footprints"] = [f for f in J["footprints"] if not me(f)] + [dict(id="S5", poly=box(-5.4, -43.6, 3.4, -36.0)), dict(id="S5_patio", poly=box(-1.6, -36.05, 3.42, -33.5)), dict(id="S5_bed", poly=[[-5.42, -36.02], [-1.62, -36.02], [-1.66, -35.3], [-2.3, -35.07], [-3.3, -35.13], [-4.3, -34.97], [-5.2, -35.07], [-5.62, -35.45]]), dict(id="S5_ring", poly=[[-4.6 + .62 * math.cos(t / 9 * math.pi), -31.6 + .55 * math.sin(t / 9 * math.pi)] for t in range(18)])]; wr("lots.json", J)
P = rd("plants.json"); n = len(P["beds"]); P["beds"] = [b for b in P["beds"] if not me(b)]; q_ = len(P["pot"]); P["pot"] = [p for p in P["pot"] if not (-13 < p[0] < 11 and -51 < p[1] < -29.5)]; print("old pots and window boxes removed:", q_ - len(P["pot"])); wr("plants.json", P); print("S5 patched, old beds removed:", n - len(P["beds"]))
