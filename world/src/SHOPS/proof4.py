"""python proof4.py    short list of game pictures after a small repair -> proof4.json (pictures in checks/SHOPS/ue4)"""
import json, math
d = json.load(open("proof3.json")); keep = "_warm door aisle counter shelf veg cl1 cl2 cl3 cool produce bread prod2 cards stool posters wall3 till3 rail3 n012 n013 n087 n096a n096b n097 flyers i_z_backwall_p08 i_z_freezer news rack".split(); S = [s for s in d["shots"] if s["name"] in keep]
M = [s for s in d["shots"] if s["name"] == "n096a"][0]
def cam(n, p, q, fov):
    f = [b - a for a, b in zip(p, q)]; l = math.sqrt(sum(x * x for x in f)); s = dict(M, name=n); s["pos"] = [round(x, 4) for x in p]; s["fwd"] = [round(x / l, 5) for x in f]; f = s["fwd"]; h = math.hypot(f[0], f[1]); s["up"] = [round(-f[0] * f[2] / h, 5), round(-f[1] * f[2] / h, 5), round(h, 5)]
    for k in s:
        if "fov" in k: s[k] = fov
    return s
MX = json.load(open("../TOWN/shells.json"))["grocer"]["matrix_uvw_to_film"]; T = lambda p: [sum(MX[i][j] * (*p, 1.)[j] for j in range(4)) for i in range(3)]
S += [cam("n102", (120.72, -293.35, -4.10), (120.07, -293.82, -5.17), 60), cam("n102b", (121.6, -293.2, -3.55), (119.4, -294.4, -5.17), 60)]
S += [cam("handle", T((5.35, 8.55, 1.35)), T((5.28, 9.42, 1.17)), 55), cam("highshelf", T((6.6, 6.9, 1.7)), T((7.0, 10.2, 2.75)), 72), cam("floorlow", T((5.31, 2.3, .95)), T((5.31, 6.0, .0)), 72), cam("wallcards", T((11.6, 3.0, 1.6)), T((12.5, 3.2, 1.55)), 45)]
d["shots"] = S; d["out"] = d["out"].replace("ue3", "ue4"); json.dump(d, open("proof4.json", "w"), indent=1); print(len(S), [s["name"] for s in S])
