"""water surfaces: creek ribbon, pond outlet, pond. uv = metres along / across, colour = foam, speed/2, still"""
import numpy as np, json, ck, uemat, cground as g, plan
from plan import ss, noise
FOAM = []      # (s, u, radius, strength): stones in the creek add themselves here before build()
def wmat(name, **o):
    m = uemat.glass(name); m["own"] = json.dumps(dict(parent="/Game/CREEK/M_CreekWater", num=o.get("num", {}), vec=o.get("vec", {}))); return m
def surface(s):
    """water height along the creek with rounded falls instead of the plan's straight ramps"""
    h = plan._water_s(s)
    for f, d in plan.FALLS: h = h + d * np.clip((s - f) / 1. + .5, 0, 1) - d * ss(f - .38, f + .42, s)
    return h
def ribbon(name, at, hf, half, s0, s1, ds, nu, mat, speed, foam, extra=.75):
    S = np.arange(s0, s1 + ds * .5, ds); q = np.linspace(-1, 1, nu); S2, Q = np.meshgrid(S, q, indexing="ij"); U = Q * (half(S2) + extra); x, y, _ = at(S2, U); z = hf(S2, U); V = np.stack([x, y, z], -1).reshape(-1, 3); n, m = S2.shape; k = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)[None]).ravel(); F = np.stack([k, k + m, k + m + 1, k + 1], 1)
    a, b = V[F[:, 1]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 0]]; F = F if np.cross(a, b)[:, 2].mean() > 0 else F[:, ::-1]; C = np.stack([np.clip(foam(S2, U), 0, 1), np.clip(speed(S2, U) / 2, 0, 1), np.zeros_like(S2)], -1)
    for p in plan.POOLS if name.startswith("CREEK_water_s") else []: C[..., 2] = np.maximum(C[..., 2], .8 * np.exp(-((S2 - p) / 5.) ** 2))
    dz = np.gradient(z, axis=0) / ds; T = np.stack(g.creek_at(S2, 0.)[2:] if False else [S2], -1); me = ck.mesh(name, V, F, uv=np.stack([S2, U], -1).reshape(-1, 2), col=C.reshape(-1, 3), mats=[mat]); ck.obj(name, me, solo=1, ue_col=0, ue_shadow=0); return me
def build():
    m = wmat("CREEK_water"); pm = wmat("CREEK_pond_water", num=dict(rough=.02, wind_bump=1., refract=1.15), vec=dict(absorb=[1.25, .95, 1.75], scatter=[.050, .055, .022])); L = plan.length(plan.CREEK)
    def speed(s, u): hw = plan.creek_hw(s); v = .42 / (hw * 2 * (plan.creek_depth(s) + .06)) * 1.0; v = v + sum(1.1 * np.exp(-((s - f - .4) / 1.1) ** 2) * min(1.2, d / .3) for f, d in plan.FALLS); return np.clip(v * (1 - .75 * np.clip(np.abs(u) / hw, 0, 1.2) ** 3), .03, 1.7)
    def foam(s, u):
        hw = plan.creek_hw(s); r = np.abs(u) / hw; o = np.zeros_like(s)
        for f, d in plan.FALLS: k = min(1.3, d / .26); j = f + .22 * noise(u * 1. + f, s * 0, 1.3); o = np.maximum(o, .95 * k * np.exp(-((s - j - .28) / .38) ** 2)); o = np.maximum(o, .62 * k * np.exp(-np.clip(s - j - .3, 0, 99) / (1.5 + 1.3 * k)) * (s > j + .2)); o = np.maximum(o, .35 * k * np.exp(-((s - j + .15) / .3) ** 2))
        v = speed(s, u); o = np.maximum(o, np.clip((v - .62) * .45, 0, .4) * (.6 + .5 * noise(s, u * 1., .9))); o = np.maximum(o, .16 * ss(.72, 1.0, r) * (.5 + noise(s, u, .7)))
        for fs, fu, fr, st in FOAM:
            a = np.abs(s - fs) < 5
            if a.any(): ds, du = s[a] - fs, u[a] - fu; e = np.hypot(ds, du) / fr; w = st * np.maximum(np.exp(-((e - 1.05) / .28) ** 2) * (ds < fr * .3), .8 * np.exp(-(np.abs(du) / (fr * (.55 + .1 * np.clip(ds, 0, 9) / fr))) ** 4) * np.exp(-np.clip(ds - fr, 0, 99) / (1.6 * fr + .3)) * (ds > 0)); o[a] = np.maximum(o[a], w)
        return o
    def zw(s, u):
        r = np.clip(np.abs(u) / plan.creek_hw(s), 0, 1); z = surface(s); sp = np.clip((speed(s, u) - .45) * 1.4, 0, 1); z = z + sp * (1 - r ** 2) * (.016 * np.sin(s * 9.5 + 2.2 * noise(s, u, 1.4)) + .014 * noise(s * 1., u * 2.2, .45)); return z + .004
    n = int(np.ceil(L / 60))
    for i in range(n): ribbon(f"CREEK_water_s{i:02d}", g.creek_at, zw, plan.creek_hw, i * 60., min(L, (i + 1) * 60.), .2, 28, m, speed, foam)
    O, ocs = plan._along(plan.OUTLET); s = np.linspace(0, ocs[-1], 400); e = plan.pond_e(np.interp(s, ocs, O[:, 0]), np.interp(s, ocs, O[:, 1])); s0 = float(s[np.argmax(e > 1.03)])
    def oat(s, off): s = np.asarray(s); a, b = np.clip(s - .5, 0, ocs[-1]), np.clip(s + .5, 0, ocs[-1]); dx, dy = np.interp(b, ocs, O[:, 0]) - np.interp(a, ocs, O[:, 0]), np.interp(b, ocs, O[:, 1]) - np.interp(a, ocs, O[:, 1]); h = np.arctan2(dy, dx); return np.interp(s, ocs, O[:, 0]) - np.sin(h) * off, np.interp(s, ocs, O[:, 1]) + np.cos(h) * off, h
    ribbon("CREEK_water_outlet", oat, lambda s, u: plan.outlet_water(s) + .003, lambda s: .62 + 0 * s, s0, ocs[-1] - .4, .12, 12, m, lambda s, u: np.clip(.45 + 1.0 * np.exp(-((s - 5.8) / .9) ** 2), 0, 1.6) * (1 - .6 * np.abs(u)), lambda s, u: np.maximum(.95 * np.exp(-((s - 5.75) / .35) ** 2), .7 * np.exp(-np.clip(s - 5.8, 0, 99) / 1.6) * (s > 5.6)), extra=.35)
    st = .5; X, Y = np.meshgrid(np.arange(-226, -166, st), np.arange(136, 180, st), indexing="ij"); E = plan.pond_e(X, Y); ok = E < 1.10; id_ = np.full(X.shape, -1); id_[ok] = np.arange(ok.sum()); a, b, c, d = id_[:-1, :-1], id_[1:, :-1], id_[1:, 1:], id_[:-1, 1:]; k = (a >= 0) & (b >= 0) & (c >= 0) & (d >= 0); F = np.stack([a[k], b[k], c[k], d[k]], 1); V = np.stack([X[ok], Y[ok], np.full(ok.sum(), plan.POND_Z + .002)], 1); C = np.zeros((len(V), 3)); C[:, 2] = 1; me = ck.mesh("CREEK_pond", V, F, uv=V[:, :2], col=C, mats=[pm]); ck.obj("CREEK_pond", me, solo=1, ue_col=0, ue_shadow=0)
    print("BY water ok", n, "pieces, outlet starts", round(s0, 2), flush=True)
