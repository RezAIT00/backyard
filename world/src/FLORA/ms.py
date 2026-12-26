"""ms.py    scanned weeds (Megascans, assets/ms) as true leaf geometry: every card is divided finely and cut along the outline of the scan, so no picture with holes is needed (Nanite, shadows and mirrors see the real leaf).
get(KEY, VAR) -> fl.M in metres, foot at 0. Needs assets/flora/ms/NAME.npz (ms_read.py) and copies the pictures to assets/flora/tex/FL_ms*_col.jpg/_nor.jpg.   python ms.py = list with sizes"""
import numpy as np, glob, os, shutil, fl
from PIL import Image
R = "C:/Backyard/assets"
KEYS = dict(msdan="leafy_dandelions_qmbrl_mid", mscurb="curbside_weeds_uldlfcwja_mid", msros="curbside_weeds_ujzjfexja_mid", msdock="leafy_weeds_rbcuh_mid", mslet="leafy_weeds_rbpir_mid", mscvar="clover_varieties_rbpof_mid", msclo="clovers_rbdjz_mid", msdl1="dead_leaves_rbtpo_mid", msdl2="dead_leaves_rbrka_mid", msdl3="dead_leaves_rbtnz_mid", mshyd="bigleaf_hydrangea_vgztealha_mid", msbox="boxwood_wfypfa3ha_mid", mspop="field_poppy_vmcobd0ja_mid")
# The colour files of the PLANT scans are not sRGB: a dock leaf reads (7, 10, 2), nearly black, the maker's own preview shows it mid green, and dandelion flowers come out orange. Read with the power 1.3 and a gain per plant the leaf gets the 10 to 12 % green of a real one, the flower stays yellow.
GAIN = dict(msros=.65, mslet=1.3, msclo=.7, mscvar=.52, mshyd=3.1, msbox=2.5)
BLOOM = dict(mshyd=(.56, .43, .66))      # flower scans are pure blue in the file: brightness from the scan, colour from a photograph
_A = {}
def bloom(key, f, v):
    if key not in BLOOM: return v
    x = np.asarray(Image.open(f).convert("RGB"), "f4") / 255; w = np.clip((x[..., 2:3] - 1.25 * x[..., 1:2] - .03) / .05, 0, 1); l = (x[..., 2:3] * .75 + x[..., :2].mean(-1, keepdims=True)); red = np.clip(x[..., :1] / (x[..., 1:2] + .02) - 1., -.3, .8); return v * (1 - w) + w * np.clip(l / .62, 0, 1.45) ** .9 * np.array(BLOOM[key], "f4") * (1 + red * [.25, -.12, .0])
def alpha(key):
    """outline of the scan as a soft field, > 0 inside, and the pictures in our folder"""
    if key not in _A:
        d = f"{R}/ms/{KEYS[key]}"; pick = lambda s: [f for f in glob.glob(f"{d}/*_2K_{s}.jpg") if "Billboard" not in f][0]
        for s, t in (("BaseColor", "col"), ("Normal", "nor")):
            q = f"{R}/flora/tex/FL_{key}_{t}.jpg"
            if os.path.exists(q): continue
            if t == "col": v = (np.asarray(Image.open(pick(s)).convert("RGB"), "f4") / 255) ** 1.3 * GAIN.get(key, 1.) * [.92, 1., 1.]; v[..., 2] += .2 * np.minimum(v[..., 1], .15) * np.clip((1.3 - v[..., 0] / (v[..., 1] + 1e-4)) / .3, 0, 1); v = np.clip(v, 0, .24) if key in ('mshyd', 'msbox') else np.clip(v, 0, 1); v = bloom(key, pick(s), v); Image.fromarray((np.where(v < .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055) * 255 + .5).astype("u1")).save(q, quality=95)
            else: n = np.asarray(Image.open(pick(s)).convert("RGB")).copy(); n[..., 1] = 255 - n[..., 1]; Image.fromarray(n).save(q, quality=95)      # scans have green up, our materials want green down
        import cv2
        a = np.asarray(Image.open(pick("Opacity")).convert("RGB"), "f4")[..., 0]; a = a / max(np.percentile(a, 99.5), 1.); _A[key] = cv2.GaussianBlur(a, (0, 0), 1.1) - .5
    return _A[key]
def look(A, u):
    h, w = A.shape; x, y = np.clip(u[:, 0] % 1. * w - .5, 0, w - 1.001), np.clip((1 - u[:, 1] % 1.) * h - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); a, b = x - i, y - j; return (A[j, i] * (1 - a) + A[j, i + 1] * a) * (1 - b) + (A[j + 1, i] * (1 - a) + A[j + 1, i + 1] * a) * b
def get(key, var, px=9., gain=1., trans=.55, s=1.):
    """gain 1 = colour of the scan as it is (fl.write divides leaf colours by 4, the material multiplies by 4)"""
    q = np.load(f"{R}/flora/ms/{KEYS[key]}.npz"); A = alpha(key); V, T, U = q["v_" + var], q["t_" + var], q["u_" + var]; N0 = fl.normals(V, T); P, UU, NN = V[T].astype(float), U.astype(float), N0[T].astype(float)
    for _ in range(9):      # divide every triangle at its longest side in the picture until all sides are short
        e = np.linalg.norm((UU - np.roll(UU, -1, 1)) * A.shape[0], axis=2); k = e.argmax(1); big = e.max(1) > px
        if not big.any(): break
        i = np.nonzero(big)[0]; a, b, c = k[i], (k[i] + 1) % 3, (k[i] + 2) % 3; f = lambda X: (X[i, a], X[i, b], X[i, c], (X[i, a] + X[i, b]) / 2); st = lambda X: np.concatenate([X[~big], np.stack([f(X)[0], f(X)[3], f(X)[2]], 1), np.stack([f(X)[3], f(X)[1], f(X)[2]], 1)]); P, UU, NN = st(P), st(UU), st(NN)
    sc = s; s = look(A, UU.reshape(-1, 2)).reshape(-1, 3); inn = s > 0; n = inn.sum(1); out = [(P[n == 3], UU[n == 3], NN[n == 3])]
    for want in (1, 2):      # triangles on the outline: cut where the field is zero
        i = np.nonzero(n == want)[0]; odd = (inn[i] if want == 1 else ~inn[i]).argmax(1); o = np.stack([odd, (odd + 1) % 3, (odd + 2) % 3], 1); g = lambda X: X[i[:, None], o]; S = g(s); t1, t2 = [np.clip(S[:, 0] / (S[:, 0] - S[:, j]), .02, .98)[:, None] for j in (1, 2)]
        def cut(X): X = g(X); return X[:, 0], X[:, 1], X[:, 2], X[:, 0] * (1 - t1) + X[:, 1] * t1, X[:, 0] * (1 - t2) + X[:, 2] * t2
        c = [cut(X) for X in (P, UU, NN)]
        if want == 1: out.append(tuple(np.stack([x[0], x[3], x[4]], 1) for x in c))
        else: out.append(tuple(np.concatenate([np.stack([x[3], x[1], x[2]], 1), np.stack([x[3], x[2], x[4]], 1)]) for x in c))
    P, UU, NN = [np.concatenate([o[j] for o in out]).reshape(-1, 3 if j != 1 else 2) for j in range(3)]; key_ = np.round(np.concatenate([P * 2e5, UU * 2e5], 1)).astype(np.int64); _, first, inv = np.unique(key_, axis=0, return_index=True, return_inverse=True); T2 = inv.reshape(-1, 3); T2 = T2[(T2[:, 0] != T2[:, 1]) & (T2[:, 1] != T2[:, 2]) & (T2[:, 0] != T2[:, 2])]
    V2 = P[first] * sc; m = fl.M(); m.add(V2, T2, gain * np.ones(3), ("leaf", key), UU[first], fl.nrm(NN[first]), trans); return m
def variants(key): return sorted(k[2:] for k in np.load(f"{R}/flora/ms/{KEYS[key]}.npz").files if k[:2] == "v_")
if __name__ == "__main__":
    for k in KEYS:
        if not os.path.exists(f"{R}/flora/ms/{KEYS[k]}.npz"): print(k, "not read yet"); continue
        for v in variants(k): m = get(k, v); a, b = m.bounds(); print(k, v, m.nt if not callable(m.nt) else m.nt(), "size", (b - a).round(3), "low", a.round(3))
        c = np.asarray(Image.open(f"{R}/flora/tex/FL_{k}_col.jpg").convert("RGB"), float) / 255; al = alpha(k) > .2; c = np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)[al]; print("   albedo", c.mean(0).round(3))
