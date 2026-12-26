"""Megascans rocks (binary FBX, read here without Blender) -> assets/ms/_made/CREEK/rocks.npz: KEY|P points (m, z up, base at 0), |T triangles, |U corner uv (v up), |N corner normals.   WORLD_py ms_conv.py"""
import struct, zlib, glob, numpy as np
R = "C:/Backyard/assets/ms/"; DT = dict(f="f4", d="f8", l="i8", i="i4", b="i1")
def fbx(p):
    b = open(p, "rb").read(); ver = struct.unpack_from("<I", b, 23)[0]; big = ver >= 7500; hs = 25 if big else 13
    def node(o):
        end, np_, pl = struct.unpack_from("<QQQ" if big else "<III", b, o); nl = b[o + hs - 1]; nm = b[o + hs:o + hs + nl].decode("latin1"); q = o + hs + nl; P = []
        if end == 0: return None, o + hs
        for _ in range(np_):
            t = chr(b[q]); q += 1
            if t in "YCIFDL": s = dict(Y="<h", C="<?", I="<i", F="<f", D="<d", L="<q")[t]; P.append(struct.unpack_from(s, b, q)[0]); q += struct.calcsize(s)
            elif t in "SR": n = struct.unpack_from("<I", b, q)[0]; P.append(b[q + 4:q + 4 + n]); q += 4 + n
            else: n, enc, cl = struct.unpack_from("<III", b, q); d = b[q + 12:q + 12 + cl]; P.append(np.frombuffer(zlib.decompress(d) if enc else d, DT[t], n)); q += 12 + cl
        K = []
        while q < end:
            k, q = node(q)
            if k is None: break
            K.append(k)
        return (nm, P, K), end
    o, L = 27, []
    while o < len(b) - 160:
        n, o = node(o)
        if n is None: break
        L.append(n)
    return L
kid = lambda n, k: next((c for c in n[2] if c[0] == k), None)
def geo(p):
    L = fbx(p); ob = next(n for n in L if n[0] == "Objects"); gs = next(n for n in L if n[0] == "GlobalSettings"); S = {c[1][0].decode(): c[1][4:] for c in kid(gs, "Properties70")[2]}; unit = S["UnitScaleFactor"][0] / 100; up = S["UpAxis"][0]; out = []; k0 = 0
    for g in (n for n in ob[2] if n[0] == "Geometry" and kid(n, "Vertices")):
        V = kid(g, "Vertices")[1][0].reshape(-1, 3).astype(float); I = kid(g, "PolygonVertexIndex")[1][0].astype(np.int64); e = I < 0; v = np.where(e, ~I, I); st = np.r_[0, np.nonzero(e)[0][:-1] + 1]; ln = np.nonzero(e)[0] - st + 1; C = np.concatenate([np.stack([st[ln > j + 1], st[ln > j + 1] + j, st[ln > j + 1] + j + 1], 1) for j in range(1, ln.max() - 1)])     # corners of a fan
        def layer(nm, a, ix, d): l = kid(g, nm); x = kid(l, a)[1][0].reshape(-1, d); m = kid(l, "MappingInformationType")[1][0]; j = kid(l, ix); i = j[1][0] if j else np.arange(len(x)); return x[i[C]] if m == b"ByPolygonVertex" else x[i[v[C]]]
        out.append((V, v[C] + k0, layer("LayerElementUV", "UV", "UVIndex", 2), layer("LayerElementNormal", "Normals", "NormalsIndex", 3))); k0 += len(V)
    P, T, U, N = (np.concatenate(q) for q in zip(*out)); mods = [n for n in ob[2] if n[0] == "Model"]; pr = [(c[1][0].decode(), c[1][4:]) for m in mods for c in (kid(m, "Properties70") or (0, 0, []))[2] if c[1][0] in (b"Lcl Rotation", b"Lcl Scaling", b"PreRotation", b"Lcl Translation")]
    if up == 1: P, N = (np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1) for q in (P, N))
    return P * unit, T, U, N, dict(up=up, unit=unit, models=len(mods), props=pr)
if __name__ == "__main__":
    out = {}
    for d in ("mossy_rocks_tjmudcfda_mid", "nordic_forest_rock_small_xjijbgx_mid", "nordic_forest_cluster_rock_moss_tixkdaafa_mid", "nordic_forest_cluster_rock_small_xjijdiz_mid"):
        P, T, U, N, inf = geo(glob.glob(R + d + "/*.fbx")[0]); k = d.split("_")[-2]; P -= [0, 0, P[:, 2].min()]; fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); print(k, "tris", len(T), "size", np.ptp(P, axis=0).round(3).tolist(), "normals agree %.3f" % ((fn * N.mean(1)).sum(1) > 0).mean(), inf); out.update({k + "|P": P.astype("f4"), k + "|T": T, k + "|U": U.astype("f4"), k + "|N": N.astype("f4")})
    np.savez_compressed(R + "_made/CREEK/rocks.npz", **out)
