# camera lists for shots.sh -> film.json (film rooms), hall3.json, front.json. Positions in film metres
import json, os, copy
D = os.path.dirname(os.path.abspath(__file__)); R = "C:/Backyard/checks/HOUSE/"
A = {s["name"]: s for f in ("in1", "in2") for s in json.load(open(f"{D}/{f}.json"))["shots"]}
def s(n, p, f, ev, hfov=78, **k): return dict(name=n, pos=p, fwd=f, up=[0, 0, 1], hfov=hfov, ev=ev, **k)
def w(name, shots, out):
    q = copy.deepcopy(shots[0]); q["name"] = "warm"; json.dump(dict(out=R + out, settle=240, measure=30, shots=[q] + shots), open(f"{D}/{name}.json", "w"), indent=1); print(name, len(shots))
g = lambda n, **k: {**copy.deepcopy(A[n]), **k}
FILM = [g("f0005"), g("f0330", open=["HOUSE_back"]), g("h_far"), g("h_sofa"), g("h_kit"), g("h_din"), g("h_chair"), g("h_win"), g("h_door"), g("h_sink"), g("h_rug"), g("h_ceil"),
    s("c_table", [-1.5, -2.2, 1.0], [-.75, -.55, -.75], 1.0, 50), s("c_sink", [2.9, -1.1, 1.45], [.1, 1, -.75], .5, 55), s("c_plant", [-2.55, -4.15, 1.3], [-.55, -1, -.7], 1.0, 60), s("c_pachira", [-2.25, -1.45, 1.2], [-.55, .75, -.35], .8, 60), s("c_patio", [1.0, 1.6, 1.2], [.35, -1, -.45], -2.4, 70),
    s("c_dine", [1.0, -2.3, 1.35], [.75, -.75, -.42], .9, 50), s("d_open", [.7, -2.2, 1.6], [-.12, 1, -.1], .3, open=["HOUSE_back"]), s("d_out", [.5, 2.2, 1.65], [-.18, -1, -.1], -1.6, open=["HOUSE_back"])]
HALL = [g("a_corr"), g("a_entry"), g("a_front"), g("a_back"), g("a_stair"), g("a_study", open=["HOUSE_study"]), g("a_study2", open=["HOUSE_study"]), g("a_laun", open=["HOUSE_laundry"]), s("a_out", [1.2, -8.0, 1.68], [.02, -1, -.1], -.5, open=["HOUSE_front"]), s("a_living", [-.2, -6.6, 1.68], [-.02, 1, -.1], .9)]
w("film", FILM + HALL, "ue3")
F = json.load(open(f"{D}/front.json")); F["settle"] = 240
if F["shots"][0]["name"] != "warm": q = copy.deepcopy(F["shots"][0]); q["name"] = "warm"; F["shots"].insert(0, q)
json.dump(F, open(f"{D}/front.json", "w"), indent=1); print("front", len(F["shots"]), F["out"])
