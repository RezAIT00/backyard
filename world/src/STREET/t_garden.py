import sys, pickle, os, time, types; H = os.path.dirname(os.path.abspath(__file__)); sys.modules["bring"] = types.SimpleNamespace(get=lambda *a, **k: [])
import garden, lots; from mb import MB
n = [0]; MB.mesh = lambda s, name, mats: (n.__setitem__(0, n[0] + s.tris()), big.append((s.tris(), name)))[1] or name; big = []; t = time.time(); c = [0]
import plan
HS = {i: pickle.load(open(f"{H}/cache/{i}.pkl", "rb")) for i in lots.L if lots.L[i]["kind"] != "playground"}; garden.build(HS, None, lambda *a, **k: c.__setitem__(0, c[0] + 1), lambda *a: print(*a), []); print("objects", c, "unique tris", n, time.time() - t); print(sorted(big, key=lambda b: -b[0])[:8]); import collections; print(collections.Counter(a for a, _ in garden.PL))
