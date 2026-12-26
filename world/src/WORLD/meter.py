"""meter.py: the parking meters of Main Street. One mechanical head on a pipe, front (coin side) looks along -Y, dial on both sides. build(MB, hexbolt, dirt, v) for version v = 0, 1, 2 (number, time left, sticker). Print: meterprint.py"""
import json, math, os, numpy as np
CELL = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/../../../assets/other/WORLD/meter.json")); PR = "WP_meterp"; W1 = (1, 1, 1); K1 = (.55, .1, 0); C2 = (1, .06, 0)
def cell(n): x, y, w, h = CELL[n]; return lambda u, v: np.stack([x + w * np.asarray(u, float), 1 - y - h * (1 - np.asarray(v, float))], -1)
def rrect(w, h, r, k=5): return np.array([[sx * (w / 2 - r) + r * math.cos(b), sz * (h / 2 - r) + r * math.sin(b)] for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for b in np.radians(np.linspace(a0, a0 + 90, k))])
def grow(P, d):
    """outline P (counter-clockwise seen from the front) moved outwards by d"""
    e = np.roll(P, -1, 0) - P; e /= np.maximum(np.hypot(*e.T)[:, None], 1e-9); a = np.stack([e[:, 1], -e[:, 0]], 1); b = np.roll(a, 1, 0); n = a + b; n /= np.maximum(np.hypot(*n.T)[:, None], 1e-6); return P + n * d / np.clip((n * a).sum(1), .5, 1)[:, None]
def rings(m, P, st, mat, col, x=0., z=0.):
    """walls between outlines: st = [(grown by, y)...] from outside back to inside front"""
    R = [np.c_[grow(P, d)[:, 0] + x, np.full(len(P), y), grow(P, d)[:, 1] + z] for d, y in st]; c0 = np.array([x, 0, z + P[:, 1].mean()])
    for (a, da), (b, db) in zip(zip(R, st), zip(R[1:], st[1:])):
        i = np.arange(len(P)); j = (i + 1) % len(P); mid = (a[i] + a[j]) / 2 - c0; mid[:, 1] = 0; mid /= np.maximum(np.linalg.norm(mid, axis=1, keepdims=True), 1e-9); fy = -abs(db[0] - da[0]) - 1e-6; out = mid * (da[1] - db[1]) + np.array([0, fy, 0]); m.quads(np.stack([a[i], a[j], b[j], b[i]], 1), mat, col, out=out)
def face(m, P, y, mat, uv=None, col=W1, x=0., z=0.):
    w, h = np.ptp(P[:, 0]), np.ptp(P[:, 1]); u = None if uv is None else cell(uv)((P[:, 0] - P[:, 0].min()) / w, (P[:, 1] - P[:, 1].min()) / h); c = P.mean(0); n = len(P); i = np.arange(n); j = (i + 1) % n; q = lambda p: np.c_[p[:, 0] + x, np.full(len(p), y), p[:, 1] + z]; T = np.stack([np.repeat(q(c[None]), n, 0), q(P[i]), q(P[j])], 1)
    if u is not None: uc = np.repeat(u.mean(0)[None] * 0 + cell(uv)((c[0] - P[:, 0].min()) / w, (c[1] - P[:, 1].min()) / h)[None], n, 0); u = np.stack([uc, u[i], u[j]], 1)
    m.quads(T, mat, col, None, u, out=(0, -1, 0))
def tag(m, n, w, h, x, y, z, t=.0014, r=.002):
    """printed metal plate lying on y (its back), with a real edge"""
    P = rrect(w, h, r); rings(m, P, [(0, y + .004), (0, y - t + .0004), (-.0004, y - t)], "P_galv", (.8, .1, 0), x, z); face(m, grow(P, -.0004), y - t, PR, n, W1, x, z)
def screw(m, x, y, z, r=.0032): m.lathe([(0, .0016), (r * .55, .0014), (r, .0006), (r, -.001)], "P_galv", (.8, .12, 0), 12, x, y, z, axis="-y"); m.bx(x - r * .85, x + r * .85, y - .00175, y - .0012, z - .00035, z + .00035, "P_black", (.5, 0, 0), bev=0)
RB = .0830; ZC = 1.385
ST = [(1.147 - .049 * math.cos(b), .046 + .0292 * math.sin(b), .040 + .0140 * math.sin(b)) for b in np.linspace(0, math.pi / 2, 14)] + [(1.200, .0762, .0546), (1.2560, .0770, .0552), (1.2590, .0762, .0546), (1.2600, .0742, .0530), (1.2622, .0742, .0530), (1.2632, .0790, .0572), (1.2660, .0806, .0586), (1.275, .0812, .0592), (1.32, .0822, .0598), (1.360, .0829, .0600), (ZC, RB, .0600)]
def body():
    """rows (z, half width, half depth): cast vault, a groove, the housing of the clockwork, the round top"""
    t = np.r_[np.linspace(0, 1, 26)[1:-1] * math.pi / 2 * .985, math.pi / 2 * .996]; return np.array(ST + [(ZC + RB * math.sin(a), RB * math.cos(a), .0600 - .0125 * math.sin(a) ** 9) for a in t])
def build(MB, hexbolt, dirt, v=0):
    m = MB(4 + v); m.edge = .25; S = body(); nu, nv = 120, len(S) - 1; k = np.arange(len(S)) / nv
    def hd(u, q):
        z, w, d = (np.interp(q, k, S[:, i]) for i in range(3)); th = u * 2 * math.pi + math.pi / 2; c, s = np.cos(th), np.sin(th); e = np.interp(z, [1.10, 1.125, ZC, ZC + RB], [.85, .50, .46, .34]); return np.stack([np.sign(c) * np.abs(c) ** e * w, np.sign(s) * np.abs(s) ** e * d, z], 1)
    m.grid(hd, nu, nv, "P_meter", (1, .03, 0)); P, n, uv, c, kk = m.q[-1]; z = P[..., 2]; g = np.exp(-((z - 1.2612) / .0035) ** 2); side = np.clip((np.abs(P[..., 0]) - .070) / .010, 0, 1) * np.clip((np.abs(P[..., 1]) - .030) / .02, 0, 1); top = np.clip((z - 1.452) / .015, 0, 1); c = c.copy(); c[..., 0] *= (1 - .60 * g) * (1 - .30 * np.clip((1.125 - z) / .02, 0, 1)); c[..., 1] = np.clip(.03 + .10 * side + .13 * top + .12 * np.exp(-((z - 1.2655) / .003) ** 2) + .10 * np.clip((1.118 - z) / .015, 0, 1), 0, 1); m.q[-1] = (P, n, uv, c, kk)
    # window, both sides: half round frame, printed dial behind glass, needle, red flag
    a = np.linspace(0, math.pi, 25); r = .0565; D = np.r_[np.c_[r * np.cos(a), r * np.sin(a)], [[-r, -.0095], [-r + .003, -.0125], [r - .003, -.0125], [r, -.0095]]]; zc = 1.3845; left = (34, 0, 87)[v]
    for t in (0, math.pi):
        with m.at(rz=t):
            rings(m, D, [(.0085, -.048), (.0085, -.0635), (.0072, -.0655), (.0020, -.0662), (.0004, -.0655), (0, -.0640), (0, -.0600)], "P_meter", (.92, .13, 0), 0, zc); face(m, D, -.0604, PR, "dial", W1, 0, zc); face(m, grow(D, .0002), -.0646, "WP_shelter_glass", None, W1, 0, zc); b = math.radians(168 - 156 * left / 120) if t == 0 else math.radians(12 + 156 * left / 120); cz = zc - .0125 + 120 / 9e3; m.beam((-.006 * math.cos(b), -.0618, cz - .006 * math.sin(b)), (.044 * math.cos(b), -.0618, cz + .044 * math.sin(b)), .0022, .0005, "P_black", (1, 0, 0), up=(0, 1, 0), bev=0); m.lathe([(0, .0022), (.0035, .002), (.0042, 0)], "P_black", (1, 0, 0), 16, 0, -.0604, cz, axis="-y")
            if left == 0: F = rrect(.0520, .0270, .0015); face(m, F, -.0612, PR, "flag", W1, 0, zc + .0290)
    # coin side: price plate left, slots and turning handle right
    y = -.0592; tag(m, "plate", .0560, .0630, -.0345, y, 1.3155); [screw(m, -.0345 + i * .0245, y - .0014, 1.3155 + j * .0280) for i in (-1, 1) for j in (-1, 1)]
    tag(m, "coins", .0500, .0198, .0345, y, 1.3370)
    for x in (.0345 - .01545, .0345, .0345 + .01545): L = rrect(.0036, .0098, .0014, 4); rings(m, L, [(.0016, y), (.0014, y - .0030), (.0004, y - .0034), (0, y - .0030), (0, y - .0012)], "P_galv", (1, .1, 0), x, 1.3405); face(m, L, y - .00165, "P_black", None, (.25, 0, 0), x, 1.3405)
    hx, hz = .0345, 1.3010; m.lathe([(0, .0080), (.0110, .0080), (.0130, .0070), (.0140, .0040), (.0190, .0030), (.0205, .0018), (.0208, -.002)], "P_galv", (.92, .12, 0), 36, hx, y, hz, axis="-y"); w = math.radians((28, 0, -12)[v])
    with m.at(M=np.array([[math.cos(w), 0, -math.sin(w), hx], [0, 1, 0, y], [math.sin(w), 0, math.cos(w), hz], [0, 0, 0, 1.]])):
        m.lathe([(0, .0215), (.0062, .0215), (.0078, .0200), (.0082, .0070)], "P_galv", (1, .1, 0), 24, axis="-y"); q = np.linspace(-1, 1, 15); W_ = lambda s: .0078 - .0022 * s ** 2; m.grid(lambda u, s: np.stack([(u * 2 - 1) * .0205, -.0155 - .0062 * np.sign(np.sin(s * 6.2832)) * np.abs(np.sin(s * 6.2832)) ** .6, W_(u * 2 - 1) * np.sign(np.cos(s * 6.2832)) * np.abs(np.cos(s * 6.2832)) ** .7], 1), 14, 24, "P_galv", (1, .10, 0))
        for s in (-1, 1): m.lathe([(0, .0052), (.0030, .0044), (.0052, .0022), (.0058, 0), (.0052, -.0022), (.0030, -.0044), (0, -.0052)], "P_galv", (1, .1, 0), 16, s * .0200, -.0155, 0, axis="z")
    m.lathe([(0, .0016), (.0011, .0016), (.0011, 0)], "P_black", (.6, 0, 0), 8, hx, y - .0215, hz, axis="-y")
    # vault: door with a round lock, number plate, two rivets
    y = -.0552; V = rrect(.1080, .0840, .0100, 7); rings(m, V, [(.0032, y + .007), (.0030, y + .0004), (.0010, y)], "P_meter", (.93, .10, 0), 0, 1.1980); rings(m, V, [(.0010, y), (-.0008, y + .0012)], "P_black", (.30, 0, 0), 0, 1.1980); rings(m, V, [(-.0008, y + .004), (-.0008, y - .0022), (-.0024, y - .0034)], "P_meter", (.96, .16, 0), 0, 1.1980); face(m, grow(V, -.0024), y - .0034, "P_meter", None, (1, .05, 0), 0, 1.1980); y -= .0034
    tag(m, f"no{v}", .0420, .0150, 0, y, 1.2240); [screw(m, s * .0245, y, 1.2240, .0022) for s in (-1, 1)]; m.lathe([(0, .0030), (.0100, .0030), (.0112, .0036), (.0150, .0036), (.0164, .0024), (.0166, -.001)], "P_galv", (.9, .12, 0), 36, 0, y, 1.1900, axis="-y"); m.lathe([(0, .0046), (.0086, .0046), (.0092, .0040), (.0092, .0020)], "P_brass", (.9, .05, 0), 28, 0, y, 1.1900, axis="-y"); m.lathe([(0, .0052), (.0028, .0052), (.0030, .0040)], "P_black", (.4, 0, 0), 14, 0, y, 1.1900, axis="-y"); m.bx(-.0007, .0007, y - .0050, y - .0040, 1.1900, 1.1958, "P_black", (.4, 0, 0), bev=0)
    if v != 1: s = rrect(.030, .030, .0149, 8); face(m, s, y - .00025, PR, "stick", W1, -.0360 if v == 0 else .0350, 1.1735)
    # neck, pipe, notice round the pipe, foot
    m.lathe([(.0298, 1.040), (.0385, 1.0405), (.0402, 1.0425), (.0405, 1.076), (.0420, 1.082), (.0465, 1.0905), (.0485, 1.0985), (.0470, 1.1035)], "P_meter", (.80, .14, 0), 40); [hexbolt(m, x_, y_, 1.0600, .0062, .0055, "P_galv", ax) for x_, y_, ax in ((0, -.0400, "-y"), (.0400, 0, "x"))]
    m.lathe([(.0300, z_) for z_ in (-.20, .04, .08, .13, .19, .26, .34, .6, 1.05)], "P_galv", (.90, .07, 0), 36); P, n, uv, c, kk = m.q[-1]; F = lambda u, q: np.stack([.03035 * np.sin((u - .5) * 1.70), -.03035 * np.cos((u - .5) * 1.70), .900 + q * .0430], 1); m.grid(F, 20, 2, PR, W1); P, n, uv, c, kk = m.q[-1]; X = np.arctan2(P[..., 0], -P[..., 1]) / 1.70 + .5; m.q[-1] = (P, n, cell("tel")(X, (P[..., 2] - .900) / .0430), c, kk)
    m.lathe([(.0299, .0430), (.0345, .0425), (.0372, .0400), (.0382, .0200), (.0420, .0150), (.0760, .0118), (.0815, .0100), (.0830, .0070), (.0835, -.040)], "P_galv", (.72, .20, 0), 48); [hexbolt(m, .0610 * math.cos(b), .0610 * math.sin(b), .0125, .0085, .0075, "P_galv", "z", (.7, .5, 0)) for b in np.arange(4) * math.pi / 2 + math.pi / 4]
    return dirt(m, 0, .30, .45, .50)
if __name__ == "__main__":                                                   # quick look: assets/WORLD_py/Scripts/python.exe meter.py -> checks/WORLD/meter.jpg
    import sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from mb import MB; import peek; ns = {}; R = H + "/../../.."
    src = open(H + "/props.py", encoding="utf-8").read(); exec("import math, numpy as np\n" + src[src.index("def hexbolt"):src.index("# ------------------------------------------------------------------ poles, wires")], ns); V = [build(MB, ns["hexbolt"], ns["dirt"], i) for i in range(3)]; print("quads", sum(len(x[0]) for x in V[0].q), "triangles", V[0].tris()); t = {PR: R + "/assets/other/WORLD/meter_base.png"}
    peek.show(V[0], R + "/checks/WORLD/meter.jpg", [(0, 5, .75, (0, 0, 1.29), 36), (32, 14, .75, (0, 0, 1.29), 36), (-50, -8, .75, (0, 0, 1.26), 36)], t); peek.show(V[1], R + "/checks/WORLD/meter2.jpg", [(12, 4, .40, (0, 0, 1.38), 34), (15, 5, .40, (.01, 0, 1.24), 34), (25, 45, .45, (0, 0, .04), 34), (10, 8, 2.6, (0, 0, .78), 36)], t)
