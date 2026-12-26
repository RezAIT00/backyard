"""streettrees.py [names]    pruned street trees T_stmaple_a.. -> OUT/T_*.bin .pl .json + lib.json. Import: ue_flora.py trees T_stmaple_a T_stlinden_a T_stoak_a T_stcherry_a"""
import sys, json, time; from concurrent.futures import ProcessPoolExecutor
import fl, trees, pack
if __name__ == "__main__":
    t0 = time.time(); N = [q for q in trees.names() if q[0].startswith("T_st") and (len(sys.argv) < 2 or q[0] in sys.argv[1:])]
    with ProcessPoolExecutor(4) as ex:
        for nm, inf in ex.map(pack.one, N): print(nm, {k: v for k, v in inf.items() if k != "parts"}, flush=True)
    L = json.load(open(fl.OUT + "/lib.json"))
    for q in N: i = json.load(open(f"{fl.OUT}/{q[0]}.pl.json")); L[q[0]] = dict(size=[2 * i["r"], 2 * i["r"], i["h"]], nt=i["wood"], sprays=i["sprays"])
    json.dump(L, open(fl.OUT + "/lib.json", "w")); print(f"{time.time() - t0:.0f} s")
