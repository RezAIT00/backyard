"""gateways.py [write]     takes my lawn and weeds out of STREET's two garden paths N8 and K2 (HOME). Only FL_STREET. NOT imported: HOME needs MANAGER's yes."""
import sys, os, glob, numpy as np; R = "C:/Backyard"; sys.path[:0] = [R + "/world", R + "/world/src/FLORA"]
import foot, swaptree as sw
BOX = dict(N8=(108.9, 111.2, -16.95, -8.9), K2=(-84.3, -77.6, 33.7, 35.2))
s = sw.Level("FL_STREET"); n = {}
for f in glob.glob(s.D + "/*.inst"):
    m = os.path.basename(f)[:-5]
    if m[0] in "KT": continue
    if m not in s.I: s.I[m] = foot.inst(f)
    X = s.I[m]
    if not len(X): continue
    for k, (a, b, c, d) in BOX.items():
        for i in sorted(np.where((s.I[m][:, 0, 3] > a) & (s.I[m][:, 0, 3] < b) & (s.I[m][:, 1, 3] > c) & (s.I[m][:, 1, 3] < d))[0], reverse=True): s.take(m, i); n[k] = n.get(k, 0) + 1
print("out of the gateways", n); s.save() if "write" in sys.argv else print("dry run")
