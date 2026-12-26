"""trimtrees.py T_a T_b     writes these trees again with their `trim` (trees.py BIG) and tells what changed against the pack before"""
import sys, json, numpy as np, fl, trees, pack
if __name__ == "__main__":
    for q in [q for q in trees.names() if q[0] in sys.argv[1:]]:
        a = np.fromfile(f"{fl.OUT}/{q[0]}.pl", "f4").reshape(-1, 8); _, inf = pack.one(q); b = np.fromfile(f"{fl.OUT}/{q[0]}.pl", "f4").reshape(-1, 8); A = {tuple(v.round(1)) for v in a[:, :3]}; B = {tuple(v.round(1)) for v in b[:, :3]}; print(q[0], "sprays before", len(a), "now", len(b), "cut", inf.get("cut"), "same places", len(A & B), "new places", len(B - A))
