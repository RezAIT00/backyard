"""fence of old grey boards like the one of house S5: every board cut from another plank of the scan (material plank), gaps, bent and shorter ones, rust-brown screws, dirt at the foot"""
import math, numpy as np
from parts import tone
def _sh(m, P, C, U, out): c = lambda X: np.stack([X[:-1, :-1], X[:-1, 1:], X[1:, 1:], X[1:, :-1]], 2).reshape(-1, 4, X.shape[-1]); m.quads(c(P), "plank", c(C), None, c(U), out)
def boards(m, a, b, h, Z, tint=(1, 1, 1), nails=True):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); ang = math.atan2(b[1] - a[1], b[0] - a[0]); r = m.np; g = lambda s: float(Z(a[0] + math.cos(ang) * s, a[1] + math.sin(ang) * s)); x = 0.; tint = np.asarray(tint, float); th = np.array([0, .018, 0]); K = 7; zz = np.array([0, .035, .10, .22, .5, .78, 1.])
    with m.at(a[0], a[1], 0, ang):
        while x < L - .05:
            w = min(r.normal(.139, .003), L - x); z0 = g(x + w / 2) + r.uniform(.02, .06); H = h + r.normal(0, .010) - (r.uniform(.03, .2) if r.random() < .03 else 0); c = np.array([.95, .90, .82]) * tint * r.uniform(.62, 1.05) * np.array([r.uniform(.97, 1.06), 1, r.uniform(.92, 1.02)]); pk, v0 = int(r.integers(5)), r.uniform(0, 5); wr = r.normal(0, .005); bow = r.normal(0, .007) * np.sin(zz * math.pi) + r.normal(0, .004) * zz; tl = r.normal(0, .004); ex = .032; U = lambda q: (pk + .05 + .90 * q) / 5
            xl, xr = tl * zz, w - .004 + tl * zz; Zs = z0 + zz * (H - ex); y0 = -.010 + bow; F = np.array([np.stack([xl + x, y0 + wr, Zs], 1), np.stack([(xl + xr) / 2 + x, y0 - abs(wr) * .3, Zs], 1), np.stack([xr + x, y0 - wr, Zs], 1)]); vv = zz * (H - ex) + v0; foot = 1 - np.array([.52, .44, .27, .10, 0, 0, .05])[None, :, None] * r.uniform(.6, 1.1) * np.array([.85, .95, 1.1]); C = np.broadcast_to(c, F.shape) * foot; V = np.array([np.stack([np.full(K, U(q)), vv], 1) for q in (0, .5, 1)])
            _sh(m, F, C, V, (0, -1, 0)); _sh(m, F + th, C * .92, V, (0, 1, 0))
            for X, o in ((F[0], (-1, 0, 0)), (F[2], (1, 0, 0))): _sh(m, np.stack([X, X + th]), C[:2] * .7, V[:2] * [.1, 1] + [U(.05), 0], o)
            t0, t1 = F[0][-1], F[2][-1]; q = np.array([t0, t1, t1 + [-ex, 0, ex], t0 + [ex, 0, ex]]); uq = [(U(0), vv[-1]), (U(1), vv[-1]), (U(.77), vv[-1] + ex), (U(.23), vv[-1] + ex)]; m.quads([q, q + th], "plank", c, uv=[uq] * 2, out=[(0, -1, 0), (0, 1, 0)]); m.quads([[q[i], q[j], q[j] + th, q[i] + th] for i, j in ((3, 2), (2, 1), (0, 3))], "plank", c * 1.05, uv=[uq] * 3, out=[(0, 0, 1), (1, 0, 1), (-1, 0, 1)]); m.quads([[F[0][0], F[2][0], F[2][0] + th, F[0][0] + th]], "plank", c * .4, uv=[uq], out=(0, 0, -1))
            if nails:
                for zr in (.30, h - .44): [m.lathe([(0, 0), (.0045, 0), (.0032, .0022), (0, .0027)], "iron", (.30, .16, .09), 6, x + w * f, float(np.interp(z0 + zr, Zs, y0)) + .0004, z0 + zr + r.normal(0, .006), axis="-y") for f in (.28, .72)] if r.random() < .94 else 0
            x += w + r.uniform(.001, .010)
        n = max(1, round(L / 2.35)); pc = np.array([.200, .182, .152]) * (tint * .5 + .5)
        for i in range(n + 1): s = L * i / n; z = g(s); m.bx(s - .045, s + .045, .055, .145, z - .3, z + h - .02 + r.uniform(-.03, .08), "rawwood", tuple(pc), .006, "z")
        for i in range(n):
            for zr in (.33, h - .41): s0, s1 = L * i / n, L * (i + 1) / n; m.beam((s0, .034, g(s0) + zr), (s1, .034, g(s1) + zr + r.normal(0, .008)), .044, .085, "rawwood", tone(tuple(pc), r.uniform(.78, 1.1)))
