"""Makes TOWN's own textures in assets/town from Poly Haven scans. Run with the system python:  python tex.py [name ...]"""
import os, sys, glob, numpy as np, cv2
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))).replace("\\", "/"); O = R + "/assets/town/town_"; os.makedirs(os.path.dirname(O), exist_ok=True); P = R + "/assets/ph/"
def rd(id, *k, res="2k"):
    f = next(x for x in sorted(glob.glob(P + id + f"/*_{res}.*")) if any(q in os.path.basename(x).lower() for q in k)); a = cv2.imread(f, cv2.IMREAD_COLOR)[..., ::-1]; return a.astype(np.float32) / 255
lin = lambda c: np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92).astype(np.float32); srgb = lambda c: np.where(c > .0031308, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055, c * 12.92).astype(np.float32)
def wr(n, a, q=94): cv2.imwrite(O + n + ".jpg" if not n.endswith(".png") else O + n, (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q]); print("wrote", n, a.shape, "mean", a.reshape(-1, a.shape[-1]).mean(0).round(3), flush=True)
def noise(n, oct, seed, pw=1.0):
    """tileable fractal noise 0..1, n x n"""
    r = np.random.default_rng(seed); o = np.zeros((n, n), np.float32); w = 0
    for i in range(oct[0], oct[1]): k = 2 ** i; g = r.random((k, k)).astype(np.float32); g = np.pad(g, 2, "wrap"); s = n // k; u = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)[2 * s:2 * s + n, 2 * s:2 * s + n]; a = pw ** (i - oct[0]); o += u * a; w += a
    o /= w; lo, hi = np.percentile(o, (.5, 99.5)); return np.clip((o - lo) / (hi - lo), 0, 1)
def nrm(h, k):      # DirectX normal from a height picture, k = metres of height per pixel width
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return n * .5 + .5
def relay(id, rows, per, out_rows, W, H, seed, dy=0.):
    """lays the courses of a scan again in random order: same bond, no visible repeat. rows = courses in the scan, per = bricks per course"""
    D, A, N, h = rd(id, "diff", "_col"), rd(id, "_arm_"), rd(id, "nor_dx"), rd(id, "disp"); s = D.shape[0]; rg = np.random.default_rng(seed); rh = s / rows; res = []
    if A.shape[0] != s: A = cv2.resize(A, (s, s))
    k = W // s; out = [np.zeros((int(round(out_rows * rh)), W, 3), np.float32) for _ in range(4)]; last = -9
    for r in range(out_rows):
        while True:
            q = rg.integers(rows // 2) * 2 + r % 2
            if abs(q - last) > 2: break
        last = q; y0, y1 = int(round((q + dy) * rh)), int(round((q + dy) * rh)) + int(round((r + 1) * rh)) - int(round(r * rh)); a = int(round(r * rh)); sh = int(round(rg.integers(per) * s / per)); br = rg.normal(1, .025)
        for o, m in zip(out, (D, A, N, h)):
            m = np.take(m, np.arange(y0, y1) % s, 0); m = np.concatenate([np.roll(m, sh + int(round(rg.integers(per) * s / per)) * 0, 1)] * k, 1); o[a:a + len(m)] = m * (br if o is out[0] else 1)
    return [cv2.resize(o, (W, H), interpolation=cv2.INTER_AREA if o.shape[0] > H else cv2.INTER_CUBIC) for o in out]
def rowphase(id, rows, dy=0.):
    """prints how strong the bed joints line up with rows, to find rows and dy"""
    h = rd(id, "disp")[..., 0].mean(1); s = len(h); f = np.abs(np.fft.rfft(h - h.mean())); print(id, "strongest row counts", np.argsort(-f)[:6], "phase of", rows, round(float(-np.angle(np.fft.rfft(h - h.mean())[rows]) / (2 * np.pi)), 3)); v = rd(id, "disp")[..., 0]
    for r in range(2): y = int((r + .5 + dy) * s / rows); l = v[y - 6:y + 6].mean(0); g = np.abs(np.fft.rfft(l - l.mean())); print("   row", r, "bricks", np.argsort(-g[:40])[:5], "phase", np.round(np.angle(np.fft.rfft(l - l.mean())[np.argsort(-g[:40])[:2]]) / 6.283, 2))
def brick(n, id, rows, per, out_rows, seed, dy, tone=None, mort=None, sat=1., gain=1., keep=.5):
    """tone: linear colour the bricks are pulled to (keep = how much of their own colour variation stays), mort: mortar colour"""
    d, a, nn, h = relay(id, rows, per, out_rows, 4096, 4096, seed, dy); L = lin(d); hb = cv2.GaussianBlur(h[..., 0], (0, 0), 2); lo, hi = np.percentile(hb, (8, 70)); m = np.clip((hb - lo - .25 * (hi - lo)) / (.35 * (hi - lo)), 0, 1)      # 1 = brick, 0 = joint
    c = cv2.GaussianBlur((L[..., 0] - L[..., 2]) / (L.max(2) + .02), (0, 0), 1.5); m = np.maximum(m, np.clip((c - .42) / .2, 0, 1))[..., None]
    y = L.mean(2, keepdims=True); L = y + (L - y) * sat
    if tone is not None: mb = (L * m).sum((0, 1)) / m.sum(); L = L * (1 - m) + m * np.array(tone, np.float32) * ((L / mb) * keep + (y / mb.mean()) * (1 - keep))
    if mort is not None: mm = (y * (1 - m)).sum() / (1 - m).sum(); L = L * m + (1 - m) * np.array(mort, np.float32) * (y / mm)
    L *= gain; L *= (.90 + .2 * noise(4096, (1, 5), seed + 5, .7))[..., None]; a = cv2.resize(a, (2048, 2048), interpolation=cv2.INTER_AREA); wr(n + "_base", srgb(L)); wr(n + "_orm", np.dstack([a[..., 0], np.clip(a[..., 1], .55, 1), a[..., 2] * 0])); wr(n + "_n", nn)
def neutral(n, id, mean=.80, keep=.9, sat=.0, size=2048, rough=None, ao=1., contrast=1.):
    """scan with its colour taken out, average linear brightness `mean`: the Col attribute gives the colour"""
    d, a, nn = lin(rd(id, "diff", "_col")), rd(id, "_arm_"), rd(id, "nor_dx"); y = d.mean(2, keepdims=True); d = y + (d - y) * sat; d = d / d.mean(); d = 1 + (d - 1) * keep * contrast; d = d * mean; a = a.copy(); a[..., 2] = 0; a[..., 0] = 1 - (1 - a[..., 0]) * ao
    if rough: a[..., 1] = np.clip((a[..., 1] - a[..., 1].mean()) * .8 + rough, .08, 1)
    wr(n + "_base", srgb(d)); wr(n + "_orm", a); wr(n + "_n", nn)
def rock(n, seed, rough=.82, mean=.78):
    s = 2048; a, f, g = noise(s, (1, 6), seed, .8), noise(s, (6, 11), seed + 1, 1.), noise(s, (8, 11), seed + 2, 1.); pit = np.clip((g - .80) * 7, 0, 1); b = mean * (1 + .10 * (a - .5) + .10 * (f - .5)) * (1 - .28 * pit); wr(n + "_base", srgb(np.dstack([b * 1.01, b, b * .985]).astype(np.float32))); wr(n + "_orm", np.dstack([1 - .3 * pit, np.clip(rough + .1 * (f - .5), 0, 1), np.zeros_like(b)])); wr(n + "_n", nrm(f * .5 + a * .6 - pit * .5, 3.2))
def metal(n, seed, rough, spread, scr=.3, mean=.86, dents=.0008, met=0., chips=0.):
    s = 2048; a = noise(s, (1, 7), seed, .8); f = noise(s, (5, 10), seed + 1, .9); st = cv2.resize(noise(s, (2, 9), seed + 2, .9)[:256], (s, s)); g = .55 * a + .45 * f; b = mean * (1 - .16 * g) * (1 - .10 * st); r = rough + spread * (g - .5) * 2 + .06 * (f - .5); img = np.zeros((s, s), np.float32); rg = np.random.default_rng(seed)
    for _ in range(int(500 * scr)): x, y = rg.random(2) * s; l, t = rg.exponential(40), rg.normal(0, 1.2); cv2.line(img, (int(x), int(y)), (int(x + l * np.cos(t)), int(y + l * np.sin(t))), float(rg.random() * .8), 1, cv2.LINE_AA)
    b = b * (1 - .12 * img); r = np.clip(r + .15 * img, .05, 1); h = noise(s, (2, 5), seed + 3, .6) * .5 + f * .02 - img * .015; base = np.dstack([b] * 3)
    if chips:                                                                    # rust where the paint came off
        c = np.clip((noise(s, (3, 10), seed + 7, .75) - (1 - chips)) * 14, 0, 1); ru = np.dstack([.20 + .16 * f, .075 + .06 * f, .03 + .02 * f]); base = base * (1 - c[..., None]) + ru * c[..., None]; r = r * (1 - c) + .85 * c; h = h - c * .03
    wr(n + "_base", srgb(base.astype(np.float32))); wr(n + "_orm", np.dstack([np.ones_like(b), r, np.full_like(b, met)])); wr(n + "_n", nrm(h, 6 * dents * 1000))
J = dict(
 red=lambda: brick("brick_red", "red_brick", 20, 6, 40, 1, DY["red_brick"], tone=(.235, .066, .036), mort=(.30, .27, .23), keep=.75),
 orange=lambda: brick("brick_orange", "red_brick", 20, 6, 40, 2, DY["red_brick"], tone=(.33, .108, .046), mort=(.36, .32, .26), keep=.8),
 buff=lambda: brick("brick_buff", "red_brick", 20, 6, 40, 3, DY["red_brick"], tone=(.42, .30, .165), mort=(.34, .31, .26), keep=.18),
 brown=lambda: brick("brick_brown", "red_brick_03", 14, 5, 42, 4, DY["red_brick_03"], gain=1.15),
 paintbrick=lambda: neutral("paintbrick", "painted_worn_brick", .80, .8, .15), stone=lambda: rock("stone", 51), concrete=lambda: neutral("concrete", "brushed_concrete_03", .62, .9, .5),
 paintwood=lambda: neutral("paintwood", "fine_grained_wood", .84, .28, .1, rough=.46, ao=.3), plaster=lambda: neutral("plaster", "painted_plaster_wall", .80, .6, .1, rough=.85), stucco=lambda: neutral("stucco", "white_stucco", .78, .9, .3),
 tileglaze=lambda: neutral("tileglaze", "rectangular_facade_tiles", .75, .8, .1, rough=.2), cloth=lambda: neutral("cloth", "cotton_jersey", .80, .7, 0, rough=.9), linen=lambda: neutral("linen", "rough_linen", .80, .8, 0, rough=.92),
 paintmetal=lambda: metal("paintmetal", 11, .42, .12), ironrust=lambda: metal("ironrust", 21, .5, .12, chips=.22), galv=lambda: metal("galv", 31, .42, .16, scr=.6, mean=.62, met=1.), brass=lambda: metal("brass", 41, .30, .16, scr=.5, mean=.9, met=1.))
DY = dict(red_brick=.077, red_brick_03=.143)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "phase": rowphase("red_brick", 20); rowphase("red_brick_03", 14); sys.exit()
    for k in a or J: J[k]()
