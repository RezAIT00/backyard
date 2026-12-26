"""Brickwork, brick by brick. Every brick is geometry (rounded, tilted, chipped) and wears the face of one scanned brick (bricks_tex.py). Between them lies lime mortar with its own uneven surface.
Frame as in kit.py: x right, y into the wall, z up, front faces -y.  lay(m, ...) draws into an M of kit.py."""
import json, os, math, numpy as np
from kit import *
H = os.path.dirname(os.path.abspath(__file__)); LIB = json.load(open(H + "/bricks.json")); DISP = np.load(H + "/bricks_disp.npy"); DH, DW = DISP.shape
BL, BH, J = .2032, .0572, .0106                                   # old American common brick 8 x 2 1/4 inch, joint 3/8 to 7/16
PX, CR = BL + J, BH + J                                           # step along the course, height of a course
def _tpl(nx, nz):
    """grid over a brick: outer ring goes back into the mortar, second ring is the arris, third the start of the flat face"""
    u = np.r_[0, 0, .022, np.linspace(.09, .91, nx), .978, 1, 1]; v = np.r_[0, 0, .075, np.linspace(.22, .78, nz), .925, 1, 1]; NX, NZ = len(u), len(v); U, V = np.meshgrid(u, v); ix = np.minimum(np.arange(NX), np.arange(NX)[::-1]); iz = np.minimum(np.arange(NZ), np.arange(NZ)[::-1]); R = np.minimum(ix[None], iz[:, None]); return U.ravel(), V.ravel(), R.ravel(), gridf(NX, NZ)
T_FINE, T_MID = _tpl(7, 3), _tpl(3, 1)
def grain(P, s=0): return fb(P, 1., s, 3)
class Lay:
    """collects bricks, then builds them all at once"""
    def __init__(s, seed=0): s.L = []; s.rg = np.random.default_rng(seed)
    def add(s, x, z, l, h=BH, y=0., rot=0., head=False, kind=None, tone=1.): s.L.append((x, z, l, h, y, rot, head, kind, tone))
    def draw(s, m, sets, tone=None, dirt=None, fine=True, rough=1., depth=.03, mt="bricks", warp=None):
        """sets = {library set: share}. tone(n x 3 points) -> n x 3 per brick, dirt(points) -> n x 3 per vertex"""
        if not s.L: return
        rg = s.rg; n = len(s.L); A = np.array([q[:6] for q in s.L], float); head = np.array([q[6] for q in s.L]); tn = np.array([np.broadcast_to(q[8], 3) for q in s.L], float); U, V, R, F = T_FINE if fine else T_MID; K = len(U)
        names = list(sets); pr = np.array([sets[k] for k in names], float); pr /= pr.sum(); pool = [np.array(LIB[k]) for k in names]; w = rg.choice(len(names), n, p=pr); q = np.array([pool[a][rg.integers(len(pool[a]))] for a in w])
        for i, b in enumerate(s.L):
            if b[7]: q[i] = np.array(LIB[b[7]])[rg.integers(len(LIB[b[7]]))]
        # which part of the scanned face: headers take less than half of it, everything may be turned round
        L_, H_ = A[:, 2], A[:, 3]; frac = np.clip(L_ / BL, .2, 1.) * np.where(head, .92, 1.); o = rg.random(n) * (1 - frac); fu, fv = rg.random(n) < .5, rg.random(n) < .5
        cu = o[:, None] + frac[:, None] * np.where(fu[:, None], 1 - U, U); cv = np.where(fv[:, None], 1 - V, V); tu = q[:, 0:1] + (q[:, 2:3] - q[:, 0:1]) * (.012 + .976 * cu); tv = q[:, 1:2] + (q[:, 3:4] - q[:, 1:2]) * (.03 + .94 * cv)
        su = np.where(R == 0, np.where(U < .5, 1, -1) * ((U == 0) | (U == 1)), 0) * np.minimum(depth / L_[:, None], .45); sv = np.where(R == 0, np.where(V < .5, 1, -1) * ((V == 0) | (V == 1)), 0) * np.minimum(depth / H_[:, None], .45); su, sv = su * np.where(fu[:, None], -1, 1) * frac[:, None], sv * np.where(fv[:, None], -1, 1); eu, ev = q[:, 2:3] - q[:, 0:1], q[:, 3:4] - q[:, 1:2]      # sides show the face mirrored
        d = DISP[np.clip(((1 - tv) * DH).astype(int), 0, DH - 1), np.clip((tu * DW).astype(int), 0, DW - 1)]; d = np.clip(d, -.35, .25)
        jit = lambda a: rg.normal(0, a, (n, 1)); X = (U - .5) * (L_[:, None] + jit(.0012)); Z = (V - .5) * (H_[:, None] + jit(.0009)); edge = np.exp(-np.minimum(np.minimum(U, 1 - U) * L_[:, None], np.minimum(V, 1 - V) * H_[:, None]) / .006)
        Y = np.select([R == 0, R == 1, R == 2], [depth, .0042, .0006], 0.)[None] - d * .0042 * np.where(R >= 2, 1, .4) * rough + jit(.0011) * rough + jit(.007) * X / .1 * rough * .22 + jit(.007) * Z / .03 * rough * .10
        # broken corners and edges
        for c, (cu_, cv_) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
            r = np.where(rg.random(n) < .17 * rough, rg.uniform(.008, .026, n), .003)[:, None]; dist = np.hypot((U - cu_) * L_[:, None], (V - cv_) * H_[:, None]); k = np.clip(1 - dist / r, 0, 1); Y = Y + k * r * .55 * (R > 0)
        wob = rg.normal(0, .0011, (n, K)) * rough; Y = Y + np.where(R == 1, np.abs(wob) * 1.4, wob * .25); X = X + np.where(R <= 2, rg.normal(0, .0009, (n, K)) * rough, 0); Z = Z + np.where(R <= 2, rg.normal(0, .0008, (n, K)) * rough, 0)
        a = np.radians(A[:, 5] + rg.normal(0, .28, n) * rough)[:, None]; P = np.stack([A[:, 0:1] + X * np.cos(a) - Z * np.sin(a), A[:, 4:5] + Y, A[:, 1:2] + X * np.sin(a) + Z * np.cos(a)], 2)
        C_ = np.repeat(tn[:, None], K, 1) * np.clip(1 + rg.normal(0, .055, (n, 1, 1)), .8, 1.25)
        if tone is not None: C_ = C_ * tone(A[:, [0, 4, 1]])[:, None]
        P = P.reshape(-1, 3); C_ = C_.reshape(-1, 3); C_ = C_ * np.where(R == 0, .62 if depth < .05 else .9, 1.)[None].repeat(n, 0).reshape(-1, 1)
        if dirt is not None: C_ = C_ * dirt(P)
        if warp is not None: P = warp(P)
        Fa = (F[None] + (np.arange(n) * K)[:, None, None]).reshape(-1, 4); m.add(P, Fa, mt, uv=np.c_[(tu + su * eu * .97).ravel(), (tv + sv * ev * .94).ravel()], col=np.clip(C_, 0, 1), sm=True); return n
def holes(ops, z, ring=0.):
    """free intervals are cut by these [x0, x1] at height z. an op is dict(x0, x1, z0, z1, rise) with z1 = springing"""
    o = []
    for q in ops:
        r = q.get("rise", 0); top = q["z1"] + (r + ring if r else q.get("ring", ring))
        if not q["z0"] - .004 < z < top: continue
        if z <= q["z1"] or not r: a = 0. if z <= q["z1"] or not q.get("ring", ring) else -q.get("skew", 0.); o.append((q["x0"] - a, q["x1"] + a)); continue
        w = (q["x1"] - q["x0"]) / 2; c = (q["x0"] + q["x1"]) / 2; Rr = (w * w + r * r) / (2 * r); zc = q["z1"] + r - Rr; Ro = Rr + ring; h2 = Ro * Ro - (z - zc) ** 2
        if h2 > 0: hw = math.sqrt(h2); lim = (w + ring * w / Rr) * 1.0; hw = min(hw, lim); o.append((c - hw, c + hw))
    return sorted(o)
def field(lay, x0, x1, z0, z1, ops=(), bond=7, ring=.0, y=0., off=0., skip=None, tone=None, headfirst=3):
    """American common bond: running courses, every `bond`-th course headers. returns the top of the last course"""
    rg = lay.rg; n = int(round((z1 - z0) / CR)); cr = (z1 - z0) / max(n, 1)
    for k in range(n):
        z = z0 + (k + .5) * cr; hd = bond and (k + headfirst) % bond == 0; px = PX / 2 if hd else PX; H_ = holes(ops, z, ring); iv, a = [], x0
        for p, q in H_:
            if p > a + 1e-3: iv.append((a, min(p, x1)))
            a = max(a, q)
        if a < x1 - 1e-3: iv.append((a, x1))
        ph_ = (PX / 2 if k % 2 else 0) + (PX / 4 if hd else 0) + off
        for a, e in iv:
            if e - a < .02: continue
            i = math.floor((a - x0 - ph_) / px); s = [a] + [x0 + ph_ + j * px for j in range(i, i + int((e - a) / px) + 3) if a + .045 < x0 + ph_ + j * px < e - .045] + [e]
            for p, q in zip(s, s[1:]):
                p2, q2 = p + (J / 2 if p > a else J * .3), q - (J / 2 if q < e else J * .3); xm = (p2 + q2) / 2
                if q2 - p2 < .018 or (skip is not None and skip(xm, z)): continue
                lay.add(xm + rg.normal(0, .0009), z + rg.normal(0, .0009), q2 - p2, BH + (cr - CR), y, 0., head=q2 - p2 < .13, tone=1. if tone is None else tone(xm, z))
def archring(lay, q, rings=2, y=-.002, tone=1.):
    """rowlock rings over a segmental arch, or a straight soldier course when rise = 0"""
    w = (q["x1"] - q["x0"]) / 2; c = (q["x0"] + q["x1"]) / 2; r = q.get("rise", 0)
    if not r:
        n = int(round((2 * w + .2) / CR)); [lay.add(c - w - .1 + (i + .5) * (2 * w + .2) / n, q["z1"] + BL / 2 + .006, BL, (2 * w + .2) / n - J, y, 90., tone=tone) for i in range(n)]; return BL + .012
    Rr = (w * w + r * r) / (2 * r); zc = q["z1"] + r - Rr; bw = .1016
    for k in range(rings):
        R0 = Rr + .006 + k * (bw + J); ph = math.asin(min(1, w / Rr)); n = int(round(2 * ph * (R0 + bw / 2) / CR));
        for i in range(n): t = -ph + 2 * ph * (i + .5) / n; lay.add(c + (R0 + bw / 2) * math.sin(t), zc + (R0 + bw / 2) * math.cos(t), bw, 2 * ph * (R0 + bw * .35) / n - J * .9, y, 90 - math.degrees(t), head=True, tone=tone)
    return rings * (bw + J) + .006
def mortar(m, x0, x1, z0, z1, ops=(), y=.0062, g=.021, col=None, ring=0., mt="mortar", warp=None, seed=0, amp=1.):
    """uneven bed behind the bricks, with the openings cut out of the grid"""
    nx, nz = int((x1 - x0) / g) + 1, int((z1 - z0) / g) + 1; X, Z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz)); P = np.c_[X.ravel(), np.zeros(X.size), Z.ravel()]; e = fb(P, 9., seed, 3) - .5; b = vn(P, 1.7, seed + 4)
    P[:, 1] = y + (e * .0062 - np.clip(b - .80, 0, 1) * .020) * amp; F = gridf(nx, nz); cx, cz = P[F, 0].mean(1), P[F, 2].mean(1); keep = np.ones(len(F), bool)
    for q in ops:
        r = q.get("rise", 0); top = q["z1"] + (arch(q["x0"], q["x1"], 0, r, np.clip(cx, q["x0"], q["x1"])) if r else 0); keep &= ~((cx > q["x0"] - .002) & (cx < q["x1"] + .002) & (cz > q["z0"]) & (cz < top))
    c = np.ones((len(P), 3)) if col is None else col(P); P = warp(P) if warp is not None else P; m.add(P, F[keep], mt, uv=np.c_[X.ravel(), Z.ravel()], col=np.clip(c, 0, 1), sm=True)
def reveal(lay, q, depth=.2, z0=None, z1=None, sides="LR", cr=CR, base=0.):
    """bricks lining the sides of an opening are laid as thin returns: (list of transforms for a second Lay in a turned frame)"""
    return [(q["x0"], 1), (q["x1"], -1)]
