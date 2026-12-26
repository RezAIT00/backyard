"""coplane.py [mm]   finds places where the rough core of a wall (every tile slot named *_wood_rough) lies in the plane of a visible skin, or less than 1.5 mm behind it, facing the same way: brown patches in the wall. Exports only, no Blender, 20 s. Must print "0 places" """
import sys, os, cv2, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import geo, json
from concurrent.futures import ThreadPoolExecutor
MM = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5; AR = ("SHELL", "HALL", "FRONT", "EXTERIOR", "DOOR", "KITCHEN"); G = .005; core, skin = [], []
def read(q): return q, geo.T(q[1], q[0])
L = []
for a in AR:
    for m in json.load(open(f"{geo.R}/unreal/export/{a}.json"))["meshes"]:
        if "at" in m and all(s[0] in ("tile", "atlas") for s in m["slots"]) and m["size"][0] * m["size"][1] + m["size"][1] * m["size"][2] + m["size"][0] * m["size"][2] > .02: L.append((a, m["name"], m["slots"]))
with ThreadPoolExecutor(6) as x:
    for (a, n, sl), (t, c, s) in x.map(read, L):
        k = np.array([w[1].endswith("wood_rough") for w in sl])[s]; e = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); A = np.linalg.norm(e, axis=1); ok = A > 1e-9; e = e / np.maximum(A, 1e-12)[:, None]
        for b, K in ((core, k & ok), (skin, ~k & ok & (not n.endswith('_core')))): b.append((t[K], e[K], np.full(K.sum(), n)))
ct, ce, cn = (np.concatenate(q) for q in zip(*core)); st, se, sn = (np.concatenate(q) for q in zip(*skin)); print("core faces", len(ct), "skin faces", len(st)); bad = 0
for ax in range(3):
    o = [i for i in range(3) if i != ax]; k = np.abs(ce[:, ax]) > .999; pl = ct[k][:, :, ax].mean(1); T, D, N = ct[k][:, :, o], np.sign(ce[k][:, ax]), cn[k]; q = np.abs(se[:, ax]) > .9; sp, ST, SD, SN = st[q][:, :, ax].mean(1), st[q][:, :, o], np.sign(se[q][:, ax]), sn[q]; r = np.argsort(sp); sp, ST, SD, SN = sp[r], ST[r], SD[r], SN[r]
    for v in np.unique(pl.round(4)):
        for d in (-1, 1):
            m = (np.abs(pl - v) < 6e-5) & (D == d)
            if not m.any(): continue
            a, b = np.searchsorted(sp, [v - MM / 1000, v + MM / 1000]); z = np.arange(a, b)[SD[a:b] == d]
            if not len(z): continue
            lo = T[m].min((0, 1)); wh = ((T[m].max((0, 1)) - lo) / G).astype(int) + 2; I = [np.zeros((wh[1], wh[0]), np.uint8) for _ in range(2)]
            for im, tt in zip(I, (T[m], ST[z])):
                for w in ((tt - lo) / G * 16).round().astype(np.int32): cv2.fillConvexPoly(im, w, 1, cv2.LINE_8, 4)
            h = cv2.erode(I[0] & I[1], np.ones((3, 3), np.uint8)); n, lab, ss, _ = cv2.connectedComponentsWithStats(cv2.dilate(h, np.ones((9, 9), np.uint8)) & I[0], connectivity=8)
            for i in range(1, n):
                x, y, w, hh, _ = ss[i]; ar = (h[lab == i]).sum() * G * G
                b0 = lo + np.array([x, y]) * G
                if ar < .0004 or not len(set(SN[z][(ST[z].mean(1) >= b0).all(1)])): continue
                b1 = b0 + np.array([w, hh]) * G; c = (ST[z].mean(1) >= b0).all(1) & (ST[z].mean(1) <= b1).all(1); bad += 1
                print("xyz"[ax], v, "side", d, f"{ar * 1e4:.0f} cm2", "xyz"[o[0]], b0[0].round(3), b1[0].round(3), "xyz"[o[1]], b0[1].round(3), b1[1].round(3), "|", *sorted(set(N[m])), "|", *sorted(set(SN[z][c]))[:4])
print(bad, "places")
