"""C:/Python314/python.exe wallbrick.py   the brick of the houses: a running bond of 16 x 50 single scanned bricks (TOWN's library assets/town/town_bricks_*, cut from Poly Haven scans, CC0) with light, slightly weathered joints. Tile 3.4133 m, brick 203 x 58 mm, joint 10.5 mm.
-> assets/STREET/STREET_wallbrick_{base,orm,dx}.png and the key brick_red in brickfaces.json (sills, arches, chimney tops take their bricks from the same wall)"""
import cv2, json, os, sys, numpy as np; R = "C:/Backyard/"; H = os.path.dirname(os.path.abspath(__file__)); r = np.random.default_rng(41)
PX, NX, NZ = 4096, 16, 50; S = NX * (.2028 + .01053); PW, PH = S / NX, S / NZ; J = .0105; q = PX / S; lin = lambda a: (a / 255.) ** 2.2; T = R + "assets/town/town_bricks"
LB, LO, LN = (cv2.imread(T + k + ".jpg").astype(np.float32) for k in ("_base", "_orm", "_n")); reg = json.load(open(R + "world/src/TOWN/hero/bricks.json")); hh, ww = LB.shape[:2]
def noise(s, sy=None): a = np.tile(r.normal(0, 1, (PX // 4, PX // 4)).astype(np.float32), (3, 3)) if s >= 6 else None; b = cv2.GaussianBlur(a, (0, 0), s / 4, sigmaY=(sy or s) / 4)[PX // 4:PX // 2, PX // 4:PX // 2] if a is not None else cv2.GaussianBlur(r.normal(0, 1, (PX, PX)).astype(np.float32), (0, 0), s, borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT); b = cv2.resize(b, (PX, PX), interpolation=cv2.INTER_CUBIC) if b.shape[0] != PX else b; return (b - b.mean()) / b.std()
# mortar: sand and lime, lighter than the brick, a little dirt in broad patches
g1, g2, g3 = noise(.8), noise(7), noise(90); mort = np.array([.315, .372, .412])[None, None] * (1 + .10 * g1 + .07 * g2 + .09 * g3)[..., None].clip(.45, 1.6)       # b g r, linear
B, O, N, Z = mort.astype(np.float32), np.full((PX, PX, 3), 0, np.float32), np.zeros((PX, PX, 3), np.float32), (-.0040 + .00025 * g1 + .0004 * g2).astype(np.float32); O[..., 1] = 235; O[..., 2] = 255; faces = []; last = []
W = dict(red=.62, soft=.10, dark=.22, clinker=.06)
def blotch(f): a = lin(cv2.resize(LB[int((1 - f[3]) * hh) + 6:int((1 - f[1]) * hh) - 6, int(f[0] * ww) + 6:int(f[2] * ww) - 6], (8, 2), interpolation=cv2.INTER_AREA)).mean(-1); return a.std() / a.mean()      # half black, half white: the eye finds it again in every tile
P = [(k, f) for k in W for f in reg[k] if blotch(f) < .24]; nk = {k: sum(a == k for a, _ in P) for k in W}; print("faces used", nk); pr = np.array([W[k] / nk[k] for k, f in P]); mean = {k: np.mean([f[4:7] for f in reg[k]], 0) for k in W}; goal = np.array([.225, .098, .068])
wob = noise(1.6) * .30 + noise(7) * .35 + noise(24) * .55
for j in range(NZ):
    for i in range(NX):
        while True:
            a = int(r.choice(len(P), p=pr / pr.sum()))
            if a not in last[-40:]: break
        last.append(a); k, f = P[a]; x0 = (i + .5 * (j % 2)) * PW + J / 2 + r.normal(0, .0007); y0 = j * PH + J / 2 + r.normal(0, .0005); x1 = x0 + PW - J - abs(r.normal(0, .0010)); y1 = y0 + PH - J - abs(r.normal(0, .0007)); X0, X1, Y0, Y1 = (int(round(t * q)) for t in (x0, x1, y0, y1)); w, h = X1 - X0, Y1 - Y0; m = 3
        cx0, cx1, cy0, cy1 = int(f[0] * ww) + 3, int(f[2] * ww) - 3, int(round((1 - f[3]) * hh)) + 3, int(round((1 - f[1]) * hh)) - 3; cut = lambda A: cv2.resize(A[cy0:cy1, cx0:cx1], (w, h), interpolation=cv2.INTER_AREA); b, o, n = lin(cut(LB)), cut(LO), cut(LN) / 127.5 - 1; fx, fy = r.random() < .5, r.random() < .5
        if fx: b, o, n = b[:, ::-1], o[:, ::-1], n[:, ::-1] * [1, 1, -1]
        if fy: b, o, n = b[::-1], o[::-1], n[::-1] * [1, -1, 1]
        mk = mean[k]; tone = .55 + .45 * mk / goal if k in ("dark", "clinker") else np.array([1., 1, 1]) * .92 + .08 * mk / goal; t = goal * tone * np.exp(r.normal(0, .13)) * np.exp(r.normal(0, .035, 3)); c = b.reshape(-1, 3).mean(0)[::-1]; b = b * (t / np.maximum(c, 1e-3))[::-1]
        d = np.minimum(np.minimum(np.arange(w) + .5, w - .5 - np.arange(w))[None], np.minimum(np.arange(h) + .5, h - .5 - np.arange(h))[:, None]); yy, xx = np.arange(Y0, Y1) % PX, np.arange(X0, X1) % PX; ix = np.ix_(yy, xx); cr = np.hypot(np.maximum(0, 7 - np.minimum(np.arange(w) + .5, w - .5 - np.arange(w)))[None], np.maximum(0, 7 - np.minimum(np.arange(h) + .5, h - .5 - np.arange(h)))[:, None]); d = np.minimum(d, 7 - cr) if False else d - .35 * np.maximum(0, cr - 5); al = np.clip((d + wob[ix] * 1.0 - .7) / 1.5, 0, 1)[..., None]
        B[ix] = B[ix] * (1 - al) + b * al * (1 - .10 * np.clip(1 - d / 5, 0, 1))[..., None]; O[ix] = O[ix] * (1 - al) + o * al; N[ix] = n * al; lum = b.mean(-1); lum = cv2.GaussianBlur(lum, (0, 0), 1.2); Z[ix] = Z[ix] * (1 - al[..., 0]) + al[..., 0] * (r.normal(0, .00045) - .0016 * np.clip(1 - d / 5, 0, 1) ** 2 + .0010 * np.clip((lum - lum.mean()) / (lum.std() + 1e-4), -2, 2) * .3)
        if x1 < S and y1 < S: faces.append([x0 + .002, S - y1 + .002, x1 - .002, S - y0 - .002])
# lime that ran out of the joints and soot, broad and faint
v = noise(60, 160); B *= (1 + .045 * v)[..., None]; wash = np.clip(noise(40, 90) - 1.15, 0, 1)[..., None] * .16; B = B * (1 - wash) + np.array([.30, .33, .35]) * wash
Zs = cv2.GaussianBlur(Z, (0, 0), .7); gx = (np.roll(Zs, -1, 1) - np.roll(Zs, 1, 1)) * q / 2; gy = (np.roll(Zs, -1, 0) - np.roll(Zs, 1, 0)) * q / 2; n = np.stack([np.ones_like(gx), N[..., 1] * .8 - gy, N[..., 2] * .8 - gx], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); big = cv2.GaussianBlur(Z, (0, 0), 9); O[..., 2] = np.minimum(O[..., 2], 255 * np.clip(1 - (big - Z) / .0040 * .45, .45, 1)); O[..., 0] = 0
F = R + "assets/STREET/STREET_wallbrick"; cv2.imwrite(F + "_base.png", (np.clip(B, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8), [16, 2]); cv2.imwrite(F + "_orm.png", O.clip(0, 255).astype(np.uint8), [16, 2]); cv2.imwrite(F + "_dx.png", ((n * .5 + .5) * 255 + .5).astype(np.uint8), [16, 2])
D = json.load(open(H + "/brickfaces.json")); D["brick_red"] = np.round(faces, 4).tolist(); json.dump(D, open(H + "/brickfaces.json", "w")); L = B.reshape(-1, 3).mean(0)[::-1]; print("tile", round(S, 4), "m,", len(faces), "faces, mean colour linear", L.round(3), "red over blue", round(float(L[0] / L[2]), 2))
