"""ground of the hero patch around the wooden footbridge, numpy only. A 5 cm grid in a box, cached. H(x,y) = height of the finished ground, W(x,y) = weights, WL(x,y) = water level.
Form after real creeks (checks/CREEK/photos, Grays Run): a gravel bar on one side, a steep bank with a lip and roots on the other, the shore line wanders."""
import sys, math, os, hashlib, numpy as np
R = "C:/Backyard"; [sys.path.insert(0, p) for p in (R + "/world", R + "/world/src/CREEK") if p not in sys.path]
import plan, cground as g; from plan import ss, noise, dist
B = plan.BRIDGES[1]; BC = np.array(B["c"], float); BH = B["heading"]; ST = .05; X0, Y0, NX, NY = -258., -112., 760, 860      # box 38 x 43 m
S0, S1 = 292., 350.                              # creek metres that are reshaped
def bump(s, c, w): return np.exp(-((s - c) / w) ** 2)
def bar(s):
    """how much gravel bar, + left bank, - right bank"""
    return 1.0 * bump(s, 299, 6.5) + .95 * bump(s, 310, 3.8) - 1.0 * bump(s, 318.2, 2.2) + .85 * bump(s, 328.5, 4.2) - 1.0 * bump(s, 339, 5.)
def shape(x, y):
    """-> height, dict of fields"""
    u, s = plan.creek_uv(x, y); wl = plan._water_s(s); d, ps = dist(plan.PATH, x, y); au = np.abs(u); pz = plan.z(x, y)
    k = ss(S0, S0 + 6, s) * (1 - ss(S1 - 6, S1, s)) * (1 - ss(7.5, 10.5, au)); c, sn = math.cos(BH), math.sin(BH); bx, by = (x - BC[0]) * c + (y - BC[1]) * sn, -(x - BC[0]) * sn + (y - BC[1]) * c; end = (1 - ss(.9, 1.7, np.abs(by))) * (1 - ss(4.6, 5.6, np.abs(bx))) * ss(2.6, 3.3, np.abs(bx))        # bridge heads stay as planned
    tr = 1 - ss(.55, 1.5, d); fr = k * (1 - .9 * end) * (1 - .85 * tr * (au > 3)); a = fr * ss(.2, 1.0, au)
    wx, wy = .42 * noise(x, y, 2.1) + .20 * noise(x + 7, y, .75) + .07 * noise(x, y + 5, .27), .42 * noise(x + 31, y, 2.1) + .20 * noise(x, y + 17, .75) + .07 * noise(x + 11, y, .27); h = plan.z(x + wx * a, y + wy * a); hw = h - wl; sd = np.tanh(u / .25); b = bar(s); hwid = plan.creek_hw(s)
    # gravel bar: the bed rises out of the water slowly on that side
    on = np.clip(b * sd, 0, 1); of = np.clip(-b * sd, 0, 1); r = au - hwid * (1 - .85 * on) + .30 * noise(x, y, 1.7) + .12 * noise(x + 3, y, .5); top = np.where(r > 0, .20 * (1 - np.exp(-np.clip(r, 0, 9) / .9)) + .03 * noise(x, y, .9), .26 * r) + .012 * noise(x, y, .22); reach = 1 - ss(hwid + 1.6, hwid + 2.6, au); hb = np.maximum(hw * 1, np.where(on > 0, top, -9)); low = np.where((hw > top) & (hw < .75), top, hw); hw = hw + fr * on * ((np.where(hw < top, top, low * ss(.2, .75, hw) + top * (1 - ss(.2, .75, hw)))) - hw) * np.where(r < -1.2, 0, 1)
    # the other side: steeper, foot washed out, knobs where roots hold
    t = hw / .62; st = .62 * ss(.10, .62, t + .22 * noise(x, y, 1.3) + .10 * noise(x + 9, y, .45)); q = fr * of * (t > -.1) * (1 - ss(.9, 1.35, t)); hw = hw + q * (st - hw) * .8; hw = hw - .10 * fr * of * bump(au, hwid - .15, .5)
    # gentle hummocks of the wood floor, trodden path
    wood = ss(.25, .6, hw) * (1 - ss(.0, .7, 1.25 - d)); hw = hw + wood * (.055 * noise(x, y, 1.6) + .030 * noise(x + 3, y + 8, .55) + .012 * noise(x, y, .19)) + (1 - wood) * .010 * noise(x, y, .24) * (hw > -.6)
    wob = .16 * np.sin(ps * .55) + .10 * np.sin(ps * 1.3 + 1); dw = np.abs(d * np.sign((x - np.interp(ps, g.PCS, g.P_[:, 0])) * -np.sin(BH) + (y - np.interp(ps, g.PCS, g.P_[:, 1])) * np.cos(BH)) - wob); hf = .40 + .08 * np.sin(ps * .9) + .06 * noise(x, y, .8); tread = (1 - ss(hf - .18, hf + .30, dw + .10 * noise(x, y, .45))) * ss(.05, .3, hw) * np.where(np.abs(bx) < 3.75, 0, 1)
    hw = hw - .085 * tread * (1 - .8 * end) + .035 * np.exp(-((dw - hf - .30) / .20) ** 2) * (hw > .3) * (1 - end) + .014 * tread * noise(x, y, .33)
    cb = plan.creek_band(x, y); h = np.maximum(wl + hw, pz - .30) + .10 * (1 - ss(-.3, 1.2, cb)); eb = np.minimum(np.minimum(x - X0, X0 + NX * ST - x), np.minimum(y - Y0, Y0 + NY * ST - y)); h = h - .5 * (1 - ss(.1, .7, eb)) * (cb < .3); hw = h - wl; return h, dict(u=u, s=s, wl=wl, d=d, ps=ps, dw=dw, tread=tread, bar=on * fr, cut=of * fr, k=k, hwid=hwid, bx=bx, by=by, r=r)
def weights(x, y, h, q):
    """path, mud, gravel, moss (rest = leaves)"""
    hw = h - q["wl"]; n1, n2, n3 = noise(x, y, 2.6), noise(x + 40, y, .9), noise(x, y + 40, .33); slope = q["slope"]
    grav = np.maximum((1 - ss(-.02, .10, hw)) * (np.abs(q["u"]) < q["hwid"] + 3), q["bar"] * (1 - ss(.16, .34, hw + .06 * n2 + .04 * n1)) * (1 - ss(1.7, 2.7, q["r"] + .4 * n1))); steep = ss(.85, 1.5, slope + .30 * n3 + .15 * n2); mud = np.maximum(steep * (hw < 1.4) * (hw > -.05), (1 - ss(.10, .32, hw + .08 * n2)) * (1 - q["bar"])) * (1 - grav); path = q["tread"] * (1 - .55 * ss(-.15, .45, n2 + .5 * n3))      # leaves blow over the path
    lip = q["cut"] * np.exp(-((hw - .62) / .22) ** 2); moss = np.clip(ss(.05, .55, n1 * .7 + n2 * .5 - .12 + .9 * lip + .35 * q["bar"] * ss(.12, .3, hw)), 0, 1) * (1 - q["tread"]) * ss(.10, .3, hw) * (1 - .8 * steep) * (1 - grav) * (1 - ss(2.2, 5., np.abs(q["u"]) - q["hwid"]) * .55); return [np.clip(a, 0, 1).astype(np.float32) for a in (path * (1 - grav), mud, grav, moss)]
def _form():
    X, Y = np.meshgrid(X0 + ST * np.arange(NX + 1), Y0 + ST * np.arange(NY + 1), indexing="ij"); h, q = shape(X.ravel(), Y.ravel()); H = h.reshape(X.shape); q0 = np.hypot(*np.gradient(H, ST)); from scipy.ndimage import gaussian_filter as gf; m = np.clip(gf(ss(1.2, 2.2, q0), 2.) * 2, 0, 1); H = H * (1 - m) + gf(H, 1.6) * m; gx, gy = np.gradient(H, ST); f = {k: v.reshape(X.shape).astype(np.float32) for k, v in q.items()}; f.update(h=H, slope=np.hypot(gx, gy).astype(np.float32), gx=gx.astype(np.float32), gy=gy.astype(np.float32)); return f
_t = open(__file__, encoding="utf-8").read(); key = hashlib.md5((_t[:_t.index("def weights")] + _t[_t.index("def _form"):_t.index("_t = open")] + open(plan.__file__, encoding="utf-8").read()).encode()).hexdigest()[:10]; _f = f"{R}/checks/CREEK/pg_{key}.npz"      # the form is slow and kept, the weights are made anew each time
if os.path.exists(_f): F = dict(np.load(_f))
else: F = _form(); [os.remove(f"{R}/checks/CREEK/{p}") for p in os.listdir(R + "/checks/CREEK") if p.startswith("pg_") and p.endswith(".npz")]; np.savez(_f, **F)
_X, _Y = np.meshgrid(X0 + ST * np.arange(NX + 1), Y0 + ST * np.arange(NY + 1), indexing="ij"); F.update(zip(("path", "mud", "grav", "moss"), weights(_X, _Y, F["h"], F))); F["h"] = F["h"] + (ss(.25, .7, F["moss"]) * .038 * np.clip(.45 + .95 * noise(_X, _Y, .19) + .35 * noise(_X + 3, _Y, .08), 0, 1.3)).astype(F["h"].dtype)      # moss lies in cushions
_w = R + "/checks/CREEK/pg_world.npy"           # height of WORLD's ground on my grid (under.py writes it): mine must cover it, or two grounds show through each other
if os.path.exists(_w):                         # Blender's Python has no scipy: the lift is worked out outside (any of my scripts) and kept, here it is only read
    _l = f"{R}/checks/CREEK/pg_lift_{key}_{os.path.getmtime(_w):.0f}.npy"
    if not os.path.exists(_l):
        from scipy.ndimage import gaussian_filter as _g, grey_dilation as _d; [os.remove(f"{R}/checks/CREEK/{p}") for p in os.listdir(R + "/checks/CREEK") if p.startswith("pg_lift_")]; _q = np.load(_w); _e = np.minimum(np.minimum(_X - X0, X0 + NX * ST - _X), np.minimum(_Y - Y0, Y0 + NY * ST - _Y)); _q = np.where(np.isfinite(_q) & (_e > .75), np.clip(_q + .018 - F["h"], 0, .12), 0); np.save(_l, np.maximum(_q, _g(_d(_q, size=(7, 7)), 3.)))
    F["h"] = F["h"] + np.load(_l)
RING = (-287., -141., 500, 500, .2)      # x0 y0 nx ny step of ring.py's picture of WORLD's mesh
_rf = f"{R}/checks/CREEK/pg_ring.npy"; _rg = np.load(_rf) if os.path.exists(_rf) else None
def ringz(x, y):
    """WORLD's mesh, nan where unknown"""
    if _rg is None: return np.full(x.shape, np.nan)
    a, b = (x - RING[0]) / RING[4], (y - RING[1]) / RING[4]; out = (a < 0) | (b < 0) | (a > RING[2] - .01) | (b > RING[3] - .01); a, b = np.where(out, 0, a), np.where(out, 0, b); i, j = a.astype(int), b.astype(int); a, b = a - i, b - j; z = (_rg[i, j] * (1 - a) + _rg[i + 1, j] * a) * (1 - b) + (_rg[i, j + 1] * (1 - a) + _rg[i + 1, j + 1] * a) * b; return np.where(out, np.nan, z)
def _rim():
    """the rim of my ground goes under what lies next to it. In the creek WORLD's ground is 35 cm low and my older skin starts only at the border: there the rim meets that skin 2 cm below its surface (before, the bed ended as a step up to 43 cm high, seen from behind from downstream). Elsewhere it dives under WORLD's ground as before"""
    F["rimd"] = np.zeros_like(F["h"])
    if _rg is None: return
    D = np.stack([_X - X0, X0 + NX * ST - _X, _Y - Y0, Y0 + NY * ST - _Y]); e = D.min(0); k = D.argmin(0); q = e < 1.4; x, y, e, k, h = _X[q], _Y[q], e[q], k[q], F["h"][q]
    def border(o): return ringz(np.where(k == 0, X0 - o, np.where(k == 1, X0 + NX * ST + o, x)), np.where(k == 2, Y0 - o, np.where(k == 3, Y0 + NY * ST + o, y)))
    zr = border(.12); low = ss(.08, .20, zr - border(-.6)); w = 1 - ss(.15, 1.3, e); h2 = h + (zr - .02 - h) * w * low; h2 = h2 - np.maximum(0, h2 - (zr - .06)) * (1 - ss(.1, .7, e)) * (1 - low); h2 = np.where(np.isfinite(h2), h2, h); F["h"][q] = h2; F["rimd"][q] = h2 - h
_rim()
def at(n, x, y):
    """field n at points, bilinear, edge value outside the box"""
    a = np.clip((np.asarray(x, float) - X0) / ST, 0, NX - .001); b = np.clip((np.asarray(y, float) - Y0) / ST, 0, NY - .001); i, j = a.astype(int), b.astype(int); a, b, A = a - i, b - j, F[n]; return (A[i, j] * (1 - a) + A[i + 1, j] * a) * (1 - b) + (A[i, j + 1] * (1 - a) + A[i + 1, j + 1] * a) * b
def inside(x, y, m=0.): x, y = np.asarray(x), np.asarray(y); return (x > X0 + m) & (y > Y0 + m) & (x < X0 + NX * ST - m) & (y < Y0 + NY * ST - m)
def stones():
    """pstones.py's list; one that was made before the rim was lowered (no "rim" in the file) goes down with the ground"""
    f = np.load(R + "/checks/CREEK/pstones.npz"); P = f["P"].copy()
    if "rim" not in f.files: P[:, 2] += at("rimd", P[:, 0], P[:, 1])
    return P
def HZ(x, y):
    """the ground you see everywhere: the patch in the box, WORLD's mesh outside and at the rim where mine dives under it"""
    x, y = np.asarray(x, float), np.asarray(y, float); i = inside(x, y); o = np.empty(x.shape); o[i] = at("h", x[i], y[i]); q = ~inside(x, y, .8); o[~i] = g.gz(x[~i], y[~i]) if (~i).any() else 0
    if q.any(): r = ringz(x[q], y[q]); f = o[q]; k = np.isfinite(r); o[q] = np.where(k, np.where(i[q], np.maximum(f, np.where(k, r, -99)), r), f)
    return o
if __name__ == "__main__":
    import cv2; H = F["h"]; hw = H - F["wl"]; l = np.clip(.55 + (F["gx"] * .5 + F["gy"] * -.35) * .7, 0, 1.2)[..., None]; c = np.ones(H.shape + (3,)) * [40, 70, 110]
    for n, k in (("moss", [40, 120, 70]), ("mud", [30, 45, 65]), ("path", [90, 120, 160]), ("grav", [150, 155, 160])): c = c + (np.array(k) - c) * F[n][..., None]
    c = c * l; w = (hw < 0) & (np.abs(F["u"]) < F["hwid"] + 3); c[w] = c[w] * .45 + np.array([150, 90, 30]) * .5 * (1 + 1.2 * np.clip(hw[w], -.6, 0))[..., None]; im = np.ascontiguousarray(np.clip(c, 0, 255).astype(np.uint8).transpose(1, 0, 2)[::-1])
    for s in range(296, 350, 4): x, y, _ = g.creek_at(s); p = (int((x - X0) / ST), NY - int((y - Y0) / ST)); cv2.putText(im, str(s), p, 0, .5, (255, 255, 255), 1)
    cv2.imwrite(R + "/checks/CREEK/_pg.jpg", im)
    for s in (299, 306, 310, 314, 318, 323, 328, 334, 339): o = np.arange(-5, 5.1, .5); x, y, _ = g.creek_at(s, o); print(s, np.round(at("h", x, y) - at("wl", x, y), 2).tolist())
