"""newtrees.py   the two film trees with their own twigs: pack spraysb (S_locust_*, S_sprucef_*) + T_locust_a, T_spruce_film. Import: ./imp.sh spraysb: + ue_flora.py trees T_locust_a T_spruce_film"""
import fl, sprays, trees, pack, sys, json
if __name__ == "__main__":
    a = sys.argv[1:]
    o = {}
    for s in ("locust", "sprucef"): o.update({f"S_{s}_{i:02d}": m for i, m in enumerate(sprays.make(s))})
    fl.write("spraysb", o)
    for q in trees.names():
        if q[0] in ("T_locust_a", "T_spruce_film"): print(pack.one(q)[1])
    f = fl.OUT + "/lib.json"; L = json.load(open(f))      # sizes for plantings.py
    for k in ("T_locust_a", "T_spruce_film"): i = json.load(open(f"{fl.OUT}/{k}.pl.json")); L[k] = dict(size=[2 * i["r"], 2 * i["r"], i["h"]], nt=i["wood"], sprays=i["sprays"])
    json.dump(L, open(f, "w")); print("lib", len(L))
