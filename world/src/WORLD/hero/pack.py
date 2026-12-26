"""pack.py: scans -> world/hero/tex: NAME_orm.png (R shade in the pits, G roughness, B height 0..1, evenly spread), noise.png (repeats, 3 layers of soft noise), broom_{n,orm}.png (1 m of broom finish). Colour and normal of the scans are used as they are (see scans.json: files, size in metres, mean colour)"""
import os, json, glob, numpy as np, cv2; from concurrent.futures import ThreadPoolExecutor
A = "C:/Backyard/assets/"; O = "C:/Backyard/world/hero/tex/"; os.makedirs(O, exist_ok=True)
S = dict(a31=("acg", "Asphalt031", 2.), a23=("acg", "Asphalt023S", 1.25), a20=("acg", "Asphalt020L", 4.6), a15=("acg", "Asphalt015", 2.), c49=("acg", "Concrete049", 1.1), gem=("ph", "gravel_embedded_concrete", 2.), gran=("ph", "granular_concrete", 2.4), g04=("ph", "gravel_concrete_04", 2.), cr2=("ph", "cracked_concrete_02", 2.23), dirty=("ph", "dirty_concrete", 3.))
def f(d, *p):
    for q in p:
        g = glob.glob(d + "/*" + q + "*")
        if g: return g[0].replace("\\", "/")
def one(k):
    src, n, m = S[k]; d = A + src + "/" + n; c, nn, r, a, h = f(d, "_Color.", "_Diffuse_"), f(d, "_NormalDX", "_nor_dx_"), f(d, "_Roughness", "_Rough_"), f(d, "_AmbientOcclusion", "_AO_"), f(d, "_Displacement"); C = cv2.imread(c); H_, W_ = C.shape[:2]
    g = lambda p, d_: cv2.resize(cv2.imread(p, 0 if p.endswith("jpg") else cv2.IMREAD_ANYDEPTH | cv2.IMREAD_GRAYSCALE).astype(np.float32), (W_, H_), interpolation=cv2.INTER_AREA) if p else np.full((H_, W_), d_, np.float32)
    he = g(h, 128); he = he - cv2.GaussianBlur(cv2.copyMakeBorder(he, 256, 256, 256, 256, cv2.BORDER_WRAP), (0, 0), 60)[256:-256, 256:-256]; lo, hi = np.percentile(he[::8, ::8], (1, 99)); he = np.clip((he - lo) / max(hi - lo, 1e-6), 0, 1)
    cv2.imwrite(O + k + "_orm.png", np.stack([(he * 255).astype(np.uint8), g(r, 200).astype(np.uint8), g(a, 255).astype(np.uint8)], -1), [cv2.IMWRITE_PNG_COMPRESSION, 3]); q = (cv2.resize(C, (256, 256), interpolation=cv2.INTER_AREA).astype(float) / 255); q = np.where(q > .04045, ((q + .055) / 1.055) ** 2.4, q / 12.92).mean((0, 1))[::-1]; return k, dict(b=c, n=nn, orm=O + k + "_orm.png", size=m, mean=[round(float(v), 4) for v in q], px=W_, h=round(float(hi - lo), 1))
def per(n, lo, sl, seed):
    """noise that repeats, spectrum 1/f^sl from lo cycles per tile, spread evenly over 0..1"""
    r = np.random.default_rng(seed); k = np.hypot(np.fft.fftfreq(n)[:, None] * n, np.fft.rfftfreq(n)[None] * n); a = np.where(k >= lo, 1 / np.maximum(k, 1) ** sl, 0) * np.where(k > n * .4, 0, 1); x = np.fft.irfft2(np.fft.rfft2(r.normal(size=(n, n))) * a, s=(n, n)); s = (x - x.mean()) / x.std(); return np.clip(.5 + s * .2, 0, 1)
if __name__ == "__main__":
    with ThreadPoolExecutor(4) as e: J = dict(e.map(one, S))
    cv2.imwrite(O + "noise.png", np.stack([(per(1024, lo, sl, s) * 255).astype(np.uint8) for lo, sl, s in ((24, 1.6, 3), (3, 1.9, 2), (3, 1.7, 1))], -1)); J["noise"] = dict(orm=O + "noise.png")
    n = 2048; r = np.random.default_rng(8); k = np.fft.rfftfreq(n) * n; l = np.fft.irfft(np.fft.rfft(r.normal(size=(1, n)), axis=1) * np.exp(-((k - 260) / 170) ** 2), n=n, axis=1); l2 = np.fft.irfft(np.fft.rfft(r.normal(size=(1, n)), axis=1) * np.exp(-((k - 190) / 130) ** 2), n=n, axis=1); m = per(n, 2, 1.8, 5); y, x = np.mgrid[0:n, 0:n].astype(np.float32); sh = (per(n, 2, 2.4, 6) - .5) * 60
    ix = ((x + sh) % n).astype(int); h = l[0][ix] / l.std() * m + l2[0][ix] / l2.std() * (1 - m); h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 1.1) + .35 * (per(n, 90, .7, 9) - .5) * 4; h *= .00035; gx, gy = ((np.roll(h, -1, 1) - np.roll(h, 1, 1)) * n / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * n / 2); N = np.stack([np.ones_like(gx), -gy, -gx], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); cv2.imwrite(O + "broom_n.png", ((N * .5 + .5) * 255).astype(np.uint8)); hh = np.clip(.5 + h / h.std() * .18, 0, 1); cv2.imwrite(O + "broom_orm.png", np.stack([hh * 255, np.full_like(hh, 210), 255 - 60 * (1 - hh)], -1).astype(np.uint8)); J["broom"] = dict(n=O + "broom_n.png", orm=O + "broom_orm.png", size=1.)
    json.dump(J, open(O + "scans.json", "w"), indent=1); [print(k, v.get("px"), v.get("mean"), v.get("h")) for k, v in J.items()]
