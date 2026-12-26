"""boxy sedan of about 1979 (9eff77, a one-piece body: doors, bonnet and boot lid are cut here): chestnut brown, tan vinyl roof"""
from carkit import *
UP = .035; WHITE = np.load(ROOT + "/world/src/STREET/hero/sedan80_vinyl.npy")
WH0 = [(sx * .735, y) for sx in (-1, 1) for y in (-1.460, 1.167)]
def make(text=None, dz=None):
    PT = GC.parts(ROOT + "/assets/other/objaverse/9eff77e9c5974c0d91418339eedccccd.glb", 4.96, 90, ("police_pack", "DECALS")); R = .312; WH = WH0; brown, tan = np.array([.070, .028, .017]), np.array([.30, .225, .145]); lift = np.array([0, 0, UP])
    s = Car(88, WH, R, brown, dust=.70, mud=.72, rust=.75, arch=.355, wave=.004); s.dz = np.zeros(4) if dz is None else dz; s.dents = [((-.86, .95, .60), (1, 0, 0), ((0, 1, 0), (0, 0, 1)), (.07, .035), .005, 1.), ((.86, -.30, .74), (-1, 0, 0), ((0, 1, 0), (0, 0, 1)), (.10, .05), .007, 1.)]
    f = [(-.872, .97, .001), (-.872, .905, .02), (-.887, .70, .10), (-.893, .56, .06), (-.885, .44, .04), (-.862, .300, .03), (.163, .300, .012), (.163, .97, .001)]; b = [(.1625, .300, .012), (.743, .300, .03), (.779, .466, .05), (.798, .514, .04), (.843, .573, .05), (.93, .638, .05), (.975, .70, .05), (.993, .758, .04), (.989, .808, .03), (.984, .97, .001), (.1625, .97, .001)]
    side = lambda sx: (lambda c, n: (c[:, 0] * sx > .55) & (n[:, 0] * sx > .12) & (c[:, 2] < .8586) & (np.abs(c[:, 1]) < 1.6)); O = lambda L: rounded(L) + [0, 0]
    hood = rounded([(-.70, -2.5, .001), (.70, -2.5, .001), (.665, -.985, .03), (.35, -1.032, .1), (0, -1.050, .1), (-.35, -1.032, .1), (-.665, -.985, .03)]); boot = rounded([(-.63, 1.462, .04), (.63, 1.462, .04), (.655, 2.6, .001), (-.655, 2.6, .001)])
    loops = [("door", O(f), (1, 2), side(-1)), ("door", O(f), (1, 2), side(1)), ("door", O(b), (1, 2), side(-1)), ("door", O(b), (1, 2), side(1)), ("hood", hood, (0, 1), lambda c, n: (n[:, 2] > .35) & (c[:, 1] < -.95) & (c[:, 2] > .55)), ("boot", boot, (0, 1), lambda c, n: (c[:, 1] > 1.42) & (c[:, 2] > .742) & ((n[:, 2] > .3) | (n[:, 1] > .3)))]
    near = lambda O_, ax, pt: np.abs(sdist(pt[:, list(ax)], O_)) < .0045
    grille = None; FB = min(P[np.abs(P[:, 0]) < .3][:, 1].min() for nm, mt, P, *_ in PT if nm == "bumpers_chrome_0")
    for name, mat, P, N, UV, I in PT:
        p, n, u = P[I], N[I], UV[I]
        if "wheel" in name: continue
        if name == "body_body_0":
            n = resmooth(p); u = np.concatenate([u, resmooth(p, 179)], -1)
            cu = u[..., :2].mean(1) % 1; cx, cy = cu[:, 0], 1 - cu[:, 1]; gr = (cx > .795) & (cy > .52); bez = (cx < .34) & (cy > .715); roof = WHITE; grille = p[gr]; s.solid(p[gr] + lift, n[gr], u[gr], "iron", (.045, .045, .045), .06); s.solid(p[bez] + lift, n[bez], u[bez], "iron", (.16, .155, .15), .06)
            q, m_, w = GC.tess(p[roof] + lift, n[roof], u[roof], .05); q, m_ = s.bend(q, m_); du = s.grime(q, m_)[0]; g = fbm(q.reshape(-1, 3) * 5, 3, 3).reshape(du.shape); crack = ss(.62, .70, fbm(q.reshape(-1, 3) * [30, 9, 20], 3, 8).reshape(du.shape)) * ss(.3, .9, m_[..., 2]); s.m.quads(q, "vinyl", np.clip((tan * (.82 + .35 * g)[..., None] * (1 - .35 * crack[..., None])) * (1 - .4 * du[..., None]) + DUST * .4 * du[..., None], 0, 1), m_, boxuv(q, m_)); s.top.append(q[m_[..., 2] > .85])
            for sx in (-1, 1): s.m.tube([(sx * (a + .003), b, c + UP + .004) for a, b, c in ((.722, 1.128, .892), (.763, 1.19, .884), (.745, 1.354, .930), (.712, 1.42, .963), (.671, 1.436, .963), (.545, 1.443, .966))], .0065, "carchrome", (.84, .82, .78), 8)
            k = ~(gr | bez | roof)
            hi = clip(p[k], n[k], u[k], p[k][..., 2] - .8586); lo_ = clip(p[k], n[k], u[k], .8586 - p[k][..., 2])          # split along the belt: the door gaps end there in a straight edge
            for nm, q, m_, w in cut(*[np.concatenate(v) for v in zip(lo_, hi)], loops):
                L = [a for a in loops if a[0] == nm] if nm != "body" else loops; pid = lambda pt: np.any([near(a[1], a[2], pt - lift) & a[3](pt - lift, np.where(np.array([a[2] == (1, 2)])[:, None], np.sign(pt[:, :1]) * np.array([[1., 0, 0]]), np.array([[0, 0, 1.]]))) for a in L], 0); s.paint(q + lift, m_, w, seam=lambda pt, pid=pid: pid(pt) & ~((np.abs(pt[:, 2] - UP - .8586) < .0004) & (np.abs(pt[:, 1]) < 1.35)))
        elif mat == "glass":
            for c in comps(p): s.glass(p[c] + lift, n[c], u[c], p[c][..., 1].mean() < -.5 and abs(p[c][..., 0].mean()) < .1)
        elif "interior" in mat:
            p = p.copy()
            for c in comps(p):                                                     # stem of the inside mirror ends in the roof
                e = p[c].reshape(-1, 3); z = np.ptp(e, axis=0)
                if np.abs(e[:, 0]).max() < .14 and e[:, 2].min() > 1.10 and z.max() < .25: p[c] = np.where(p[c][..., 2:] > e[:, 2].max() - .004, p[c] + [0, 0, .016], p[c]); print("mirror", z.round(3))
            q, m_, w = GC.tess(p + lift, n, u, .035, 0.); x, y, z = q[..., 0], q[..., 1], q[..., 2]; seat = (np.abs(x) < .64) & (y > -.45); pl = np.abs(np.sin(x * math.pi / .058)); c = np.where(seat[..., None], np.array([.135, .088, .052]) * (.45 + .55 * pl ** .35)[..., None], np.where((y < -.45)[..., None], np.array([.045, .032, .024]), np.array([.105, .070, .043]))); s.m.quads(q, "vinyl", c, m_, boxuv(q, m_))
        elif mat == "lights":
            for c in comps(p):
                q, m_ = p[c] + lift, n[c]; a = q.reshape(-1, 3); sz = np.ptp(a, axis=0); mid = a.mean(0)
                if name.startswith(("bumpers", "body_lights")): continue
                if abs(mid[0]) > .78 and sz[0] < .05: s.lampat(q, m_, "amber" if mid[1] < 0 else "red", ring="iron", r=.006, off=.007)
                elif mid[1] < 0: s.lampat(q, m_, "head", ring="iron", r=.010)
                else: s.lampat(q, m_, "red" if sz[0] > .12 else "clear", ring=False, r=.006)
        elif mat == "chrome":
            p = p.copy(); old = []
            for c in comps(p):                                                     # door handles and locks: down on the skin
                q = p[c].reshape(-1, 3); e = np.ptp(q, axis=0)
                if abs(q[:, 0].mean()) > .74 and e.max() < .045 and abs(q[:, 1].mean()) < 1.4: sx = np.sign(q[:, 0].mean()); print("lock", q.mean(0).round(3), e.round(4)); s.lock(trans(sx * (np.abs(q[:, 0]).max() - .0046 - e[0] * .6), q[:, 1].mean(), (q[:, 2].min() + q[:, 2].max()) / 2 + UP) @ rotz(sx * math.pi / 2)); old.append(c); continue
                if abs(q[:, 0].mean()) > .74 and e.max() < .2 and abs(q[:, 1].mean()) < 1.4: p[c, :, 0] -= np.sign(q[:, 0].mean()) * .0046
            k = np.ones(len(p), bool); [k.__setitem__(c, False) for c in old]; p, n, u = p[k], n[k], u[k]
            s.solid(p + lift, n, u, "carchrome", (.86, .84, .80), .04)
        elif name == "bumpers_body_0":
            for c in comps(p):
                a = p[c].reshape(-1, 3).mean(0)
                if -.75 < a[0] < -.40 and a[1] < -2.25 and a[2] < .33: continue
                s.solid(p[c] + lift, n[c], u[c], "carrubber", (.55, .55, .55), .05)
        else: s.solid(p + lift, n, u, "iron", (.05, .045, .04), .08, uv="own")
    if grille is not None:                                                          # upright bars in the dark of the grille
        g = grille.reshape(-1, 3); g = g[g[:, 1] < -2.0]
        if len(g):
            z0, z1 = g[:, 2].min() + .01 + UP, g[:, 2].max() - .01 + UP; xs = np.arange(-.385, .3851, .0125); a = np.abs(g[:, 0]); k = np.polyfit(a, g[:, 1], 1); ys = np.polyval(k, np.abs(xs)); s.m.boxes(np.stack([xs - .0018, xs + .0018, ys - .012, ys + .004, 0 * xs + z0, 0 * xs + z1], 1), "iron", (.10, .10, .10), .0008)
    s.ends(); s.axle(); [s.wheel(i, W=.185, rim=.172, style="full", steer=(.05 if wy < 0 else 0), white=.0045) for i, (wx, wy) in enumerate(WH)]
    zw = s.ws[:, 2].min(); s.wiper(-.52, -.02, zw + .040, (-.40, zw + .008)); s.wiper(.08, .56, zw + .040, (.12, zw + .008)); s.aerial(-.72, -1.10, .70)
    s.plate(text, FB - .016, .430 + UP, 0, .03, "KTV 418", "SPRINGTIME"); s.plate(text, 2.322, .655 + UP, 1, 0, "KTV 418", "SPRINGTIME"); s.leaves(12); s.tuck(); return s
