"""ms_read.py NAME ...   scanned plants from assets/ms: every variant, finest version -> assets/flora/ms/NAME.npz (v_X vertices m, z up, t_X triangles, u_X uv per corner). Reads the binary FBX itself, needs no Blender.   python -P -E ms_read.py"""
import sys, glob, os, re, struct, zlib, numpy as np
R = "C:/Backyard/assets"; DT = dict(f="<f4", d="<f8", i="<i4", l="<i8", b="i1", c="i1")
def parse(f):
    B = open(f, "rb").read(); assert B[:18] == b"Kaydara FBX Binary"; ver = struct.unpack_from("<I", B, 23)[0]; big = ver >= 7500; H, n = ("<QQQB", 25) if big else ("<IIIB", 13)
    def prop(p):
        t = chr(B[p]); p += 1
        if t in "YCILFD": k = dict(Y="<h", C="<b", I="<i", L="<q", F="<f", D="<d")[t]; return struct.unpack_from(k, B, p)[0], p + struct.calcsize(k)
        if t in "SR": m = struct.unpack_from("<I", B, p)[0]; return B[p + 4:p + 4 + m], p + 4 + m
        c, enc, m = struct.unpack_from("<III", B, p); raw = B[p + 12:p + 12 + m]; return np.frombuffer(zlib.decompress(raw) if enc else raw, DT[t], c), p + 12 + m
    def node(p):
        e, k, _, l = struct.unpack_from(H, B, p); p += n
        if not e: return None, p
        nm = B[p:p + l].decode("latin1"); p += l; P = []; C = []
        for _ in range(k): v, p = prop(p); P.append(v)
        while p < e:
            c, p = node(p)
            if c is None: break
            C.append(c)
        return (nm, P, C), e
    p, out = 27, []
    while p < len(B) - n:
        c, p = node(p)
        if c is None: break
        out.append(c)
    return out
def sub(n, k): return [c for c in n[2] if c[0] == k]
def props(n): return {c[1][0].decode("latin1"): c[1][4:] for q in sub(n, "Properties70") for c in q[2]}
def rot(e): x, y, z = np.radians(e); c, s = np.cos, np.sin; X = np.array([[1, 0, 0], [0, c(x), -s(x)], [0, s(x), c(x)]]); Y = np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]); Z = np.array([[c(z), -s(z), 0], [s(z), c(z), 0], [0, 0, 1]]); return Z @ Y @ X
def read(f):
    D = parse(f); g = [n for n in D if n[0] == "GlobalSettings"][0]; gp = props(g); up = gp.get("UpAxis", [1])[0]; us = gp.get("UnitScaleFactor", [1.])[0]; Ob = [n for n in D if n[0] == "Objects"][0]; Mo = {m[1][0]: m for m in sub(Ob, "Model")}; Co = [c[1] for n in D if n[0] == "Connections" for c in n[2]]; VV, TT, UU, o = [], [], [], 0
    for G in sub(Ob, "Geometry"):
        if not sub(G, "Vertices"): continue
        v = sub(G, "Vertices")[0][1][0].reshape(-1, 3).astype(float); q = sub(G, "PolygonVertexIndex")[0][1][0].copy(); l = sub(G, "LayerElementUV")[0]; uv = sub(l, "UV")[0][1][0].reshape(-1, 2); ui = sub(l, "UVIndex"); ui = ui[0][1][0] if ui else np.arange(len(q))
        end = np.nonzero(q < 0)[0]; q[end] = ~q[end]; st = np.r_[0, end[:-1] + 1]; tri = np.concatenate([np.array([[a, a + i, a + i + 1] for i in range(1, e - a)]) for a, e in zip(st, end)]); par = [c[2] for c in Co if c[1] == G[1][0] and c[2] in Mo]; i = par[0] if par else None
        while i in Mo:
            p = props(Mo[i]); t, r, s = [np.array(p.get("Lcl " + k, d)[:3], float) for k, d in (("Translation", [0, 0, 0]), ("Rotation", [0, 0, 0]), ("Scaling", [1, 1, 1]))]; pr = np.array(p.get("PreRotation", [0, 0, 0])[:3], float); v = (v * s) @ (rot(pr) @ rot(r)).T + t; par = [c[2] for c in Co if c[1] == i and c[2] in Mo]; i = par[0] if par else None
        VV.append(v); TT.append(q[tri] + o); UU.append(uv[ui][tri]); o += len(v)
    V = np.concatenate(VV) * us / 100
    if up == 1: V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)
    return V, np.concatenate(TT), np.concatenate(UU)
if __name__ == "__main__":
    os.makedirs(R + "/flora/ms", exist_ok=True)
    for nm in sys.argv[1:]:
        o = {}
        for f in sorted(glob.glob(f"{R}/ms/{nm}/*_LOD0.fbx")):
            k = (re.findall(r"Var([A-Za-z0-9]+)_LOD0", f) or ["A"])[0]; v, t, u = read(f); o["v_" + k], o["t_" + k], o["u_" + k] = v.astype("f4"), t.astype("i4"), u.astype("f4"); print(nm, k, len(t), "size", np.round(np.ptp(v, 0), 3), "low", np.round(v.min(0), 3))
        np.savez(f"{R}/flora/ms/{nm}.npz", **o)
