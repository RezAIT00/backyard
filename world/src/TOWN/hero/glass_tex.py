"""assets/town/shopglass.png (pane of about 1.7 x 2 m) and doorglass.png (.75 x 1.2 m, handle on the right): what is on old shop glass. No rings: wiped streaks, dust in the corners, finger marks, what tape leaves behind, fine rain specks and thin runs.
R dust, G grease, B dried rain, the same roles as LIGHT's glass_dirt.png. Written with the sRGB curve, because ue_area.extra() imports the parameter as a colour picture. python glass_tex.py"""
import cv2, numpy as np
N = 2048; O = "C:/Backyard/"; ss = lambda a, b, q: (lambda t: t * t * (3 - 2 * t))(np.clip((q - a) / (b - a), 0, 1))
def scan(name, what="Opacity"):
    a = cv2.imread(O + f"assets/acg/{name}/{name}_2K-JPG_{what}.jpg", 0).astype(np.float32) / 255; return np.clip((a - np.percentile(a, 25)) / (np.percentile(a, 99.7) - np.percentile(a, 25)), 0, 1)
def make(out, seed, W, H, door):
    rg = np.random.default_rng(seed); PX, PY = N / W, N / H; X, Y = np.meshgrid((np.arange(N) + .5) / PX, H - (np.arange(N) + .5) / PY); X, Y = X.astype(np.float32), Y.astype(np.float32)      # metres, Y from the bottom
    def nz(sx, sy=None):
        """soft noise, grain in metres, 0 middle, 1 spread"""
        sy = sy or sx; k = max(1, int(min(sx * PX, sy * PY) / 3)); n = N // k; a = cv2.GaussianBlur(rg.normal(0, 1, (n + 8, n + 8)).astype(np.float32), (0, 0), max(.4, sx * PX / k), sigmaY=max(.4, sy * PY / k))[4:-4, 4:-4]; a = cv2.resize((a - a.mean()) / a.std(), (N, N), interpolation=cv2.INTER_CUBIC); return a
    n1, n2, n3 = nz(.35), nz(.09), nz(.02); ex, ey = np.minimum(X, W - X), np.minimum(Y, H - Y); fine = nz(.0016)
    R = .10 + .035 * n1 + .02 * n2 + .018 * fine
    R += .62 * np.exp(-Y / (.022 + .012 * np.clip(n2, -1, 2))) + .20 * np.exp(-Y / .20) * np.clip(1 + .5 * n2, 0, 2) + .30 * np.exp(-ex / .010) * np.clip(1 + .6 * n3, 0, 2) + .70 * np.exp(-(np.hypot(ex, Y)) / .045) * np.clip(1 + .4 * n3, 0, 2) + .35 * np.exp(-(np.hypot(ex, H - Y)) / .035)      # the cloth never reaches the corners
    for i in range(9 if door else 15):                                               # strokes of the cloth: bands of fine parallel lines along an arc, fading out where the hand lifts
        cx, cy, r0, w = rg.uniform(-.2, 1.2) * W, rg.uniform(-.3, .9) * H, rg.uniform(.35, 1.1), rg.uniform(.05, .10); r = np.hypot(X - cx, Y - cy); t = np.arctan2(Y - cy, X - cx); a0 = rg.uniform(.2, 2.4); da = rg.uniform(.25, .7) / r0
        L = rg.normal(0, 1, 1400).astype(np.float32); L = cv2.GaussianBlur(L[None], (0, 0), 1.3)[0] + 1.5 * cv2.GaussianBlur(L[None], (0, 0), 6)[0]; L = (L - L.mean()) / L.std(); q = np.interp(r - r0, np.linspace(-.7, .7, 1400), L).astype(np.float32); d_ = np.abs(t - a0); d_ = np.minimum(d_, 6.2832 - d_)
        R += (.040 * np.clip(q, -.6, 3) + .030) * np.exp(-((r - r0) / w) ** 4) * ss(da * 1.35, da * .8, d_ + .03 * n3) * np.clip(.8 + .5 * n2, 0, 2)
    G = np.zeros((N, N), np.float32)
    def touch(x, y, ang, L, a, wd=.0065):
        """one finger tip, or its drag when L is long"""
        c, s = np.cos(ang), np.sin(ang); x0, x1, y0, y1 = (int(v) for v in (max(0, (x - L - .03) * PX), min(N, (x + L + .03) * PX), max(0, (H - y - L - .03) * PY), min(N, (H - y + L + .03) * PY)))
        if x1 - x0 < 4 or y1 - y0 < 4: return
        u, v = X[y0:y1, x0:x1] - x, Y[y0:y1, x0:x1] - y; p, q = u * c + v * s, -u * s + v * c; m = np.exp(-(q / wd) ** 4) * np.where(p < 0, np.exp(-(p / .009) ** 4), np.exp(-(p / max(L, .009)) ** 2)) * a * (.62 + .38 * np.sin(q * 5200 + 3 * np.sin(p * 260))); G[y0:y1, x0:x1] = np.maximum(G[y0:y1, x0:x1], m)
    def hand(x, y, ang, a, drag=0.):
        for k in range(int(rg.integers(2, 5))): touch(x + k * .021 * np.cos(ang) + rg.normal(0, .002), y + k * .021 * np.sin(ang) + rg.normal(0, .004) + .006 * (k in (1, 2)), ang + 1.57 + rg.normal(0, .12) + (3.14 if drag < 0 else 0), abs(drag) * rg.uniform(.6, 1.2) + .010, a * rg.uniform(.6, 1.1))
    if door:
        for _ in range(17): hand(W - abs(rg.normal(.03, .08)) - .03, rg.normal(.26, .15) % H, rg.uniform(-.6, .6), rg.uniform(.10, .38), rg.choice([0, 0, .03, .07, -.05]))
        for _ in range(6): hand(rg.uniform(.1, .7) * W, rg.uniform(.25, .75) * H, rg.uniform(-.8, .8), rg.uniform(.12, .35), rg.choice([0, 0, .05]))
        G += .075 * np.exp(-((X - W + .05) / .09) ** 2 - ((Y - .22) / .16) ** 2) * np.clip(.7 + .5 * n2 + .3 * n3, 0, 2)
    else:
        for _ in range(7): hand(rg.uniform(.08, .92) * W, rg.uniform(.20, .95), rg.uniform(-.8, .8), rg.uniform(.10, .34), rg.choice([0, 0, 0, .04, .10]))
        x, y = rg.uniform(.3, .7) * W, 1.02; G += .16 * np.exp(-((X - x) / .035) ** 2 - ((Y - y) / .028) ** 2) * np.clip(1 + .5 * n3, 0, 2)        # a forehead
    G = np.clip(G * np.clip(.85 + .35 * fine, 0, 2) + .035 * np.clip(n1 + .3 * n2, 0, 2), 0, 1)
    def tape(x, y, ang, L=.045, w=.019):
        c, s = np.cos(ang), np.sin(ang); u, v = X - x, Y - y; p, q = np.abs(u * c + v * s), np.abs(-u * s + v * c); e = np.maximum(p - L / 2, q - w / 2) + .0014 * n3 + .0007 * fine; m = ss(.0012, -.0004, e); rim = np.exp(-(e / .0011) ** 2); gone = ss(-.2, .5, nz(.008) + rg.uniform(-.4, .9)); return m * gone * .30 + rim * (.35 + .4 * gone) * .26
    P = [(rg.uniform(.2, .6) * W, rg.uniform(.45, .7) * H, rg.uniform(.22, .42) * (.6 if door else 1), rg.uniform(.3, .55) * (.6 if door else 1)) for _ in range(1 if door else 2)]
    for x, y, w, h in P:                                                              # the corners of notices that hung here before
        for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            if rg.random() < .28: continue
            T = tape(x + sx * w, y + sy * h, (.785 if sx != sy else -.785) + rg.normal(0, .25)); R += T; G = np.maximum(G, T * .5)
    def lay(a, size, turn=0., at=(0, 0)):
        """a real scan (ambientCG, CC0) laid over the pane: size = metres of its height"""
        h, w = a.shape; k = h / size; c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn)); u, v = X - at[0], (H - Y) - at[1]; return cv2.remap(cv2.GaussianBlur(a, (0, 0), max(.01, k / PX * .42)), ((u * c + v * s) * k).astype(np.float32) % w, ((-u * s + v * c) * k).astype(np.float32) % h, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    of = lambda: rg.uniform(0, 2, 2)
    S1, S2 = scan("SurfaceImperfections011"), scan("SurfaceImperfections012"); drops = np.zeros((N, N), np.float32)
    for i in range(9 if door else 20):                                               # dried rain: twenty different corners of two scans, each piece shows a part of its picture only, some turned over
        x, y, q = rg.uniform(0, 1) * W, H * rg.beta(1., 1.5), rg.uniform(.16, .34); a = (S1, S2)[i % 2]; a = a[:, ::-1] if rg.random() < .5 else a; w = np.exp(-(((X - x) / q) ** 2 + ((Y - y) / (q * 1.2)) ** 2) ** 1.5 * 1.0 + .35 * n2 - .1); drops = np.maximum(drops, lay(np.ascontiguousarray(a), rg.uniform(.24, .40), rg.uniform(-3, 3), of()) * np.clip(w, 0, 1) * rg.uniform(.12, .42))
    smear, prints, dust = lay(scan("Smear002", "Roughness"), .75, rg.uniform(-25, 25), of()), lay(scan("Fingerprints009"), .34, rg.uniform(-30, 30), of()), lay(scan("SurfaceImperfections013"), .55, rg.uniform(0, 360), of())
    zone = lambda sx, lo, hi: ss(lo, hi, nz(sx) + 0 * X)
    R += .10 * smear * zone(.30, -.2, 1.1) + .16 * dust * zone(.4, .2, 1.4)
    G = np.maximum(G, prints * ((.80 * np.exp(-((X - W + .03) / .11) ** 2 - ((Y - .27) / .17) ** 2) + .16 * zone(.12, .9, 1.7)) if door else .20 * zone(.16, 1.0, 1.9) * np.exp(-((Y - .75) / .45) ** 2)))
    # rain: specks of 1 to 3 mm without a rim, thicker near the bottom, a few thin runs
    n = int(420 * W * H); im = np.zeros((N, N), np.float32); x, y = rg.uniform(0, W, n), H * rg.beta(1.1, 1.9, n)
    for a, b, d, q in zip(x, y, np.clip(rg.lognormal(-6.75, .38, n), .0005, .0022), rg.uniform(.08, .40, n)): cv2.ellipse(im, (int(a * PX * 16), int((H - b) * PY * 16)), (max(6, int(d * PX * 16)), max(6, int(d * PY * 16 * 1.15))), 0, 0, 360, float(q), -1, cv2.LINE_AA, 4) if a else None
    B = cv2.GaussianBlur(im, (0, 0), .9) * np.clip(.55 + .45 * n1 + .25 * n2, 0, 2)
    B = np.maximum(B, drops * (.42 if door else 1.))
    A = np.clip(np.dstack([R, G, B]), 0, 1); o = A[..., 0] * .055 + A[..., 1] * .05 + A[..., 2] * .09; print(out, A.mean((0, 1)).round(3), "veil", o.mean().round(4)); A = np.where(A <= .0031308, A * 12.92, 1.055 * A ** (1 / 2.4) - .055); cv2.imwrite(O + f"assets/town/{out}.png", (A[..., ::-1] * 255 + .5).astype(np.uint8)); return cv2.resize((np.clip(o / .07, 0, 1) * 255).astype(np.uint8), (int(900 * W / H), 900), interpolation=cv2.INTER_AREA)
cv2.imwrite(O + "checks/TOWN/_g.jpg", np.hstack([make("shopglass", 5, 1.7, 2.0, False), np.full((900, 10), 255, np.uint8), make("doorglass", 9, .75, 1.22, True)]), [1, 92])
