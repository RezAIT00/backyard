"""forest grown trees and brown leaf floor for the hero patch, made with FLORA's generators (read only) -> assets/flora/out/T_ck*.{bin,json,pl}, small_ck.{bin,json}.   python ptrees.py [trees[:NAME,..]] [leaves]
FLORA's trees stand in gardens: crown from 2.7 m. In a closed wood (photos: Black Forest Trail, Grays Run) stems are bare for 7 to 10 m and slim, the light comes from high up."""
import sys, os, json, time, numpy as np
R = "C:/Backyard"; sys.path.insert(0, R + "/world/src/FLORA"); import fl, trees, pack, small; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from trunk import join_height
W = dict(prof="oval", thr=.40, lump=1.7, lean=None, dead=60, kink=.06, crook=.035)
def t(kind, seed, **k): return (kind, dict({q: v for q, v in W.items() if v is not None}, seed=seed, **k))
TREES = dict(
 T_ckmaple_a=t("maple", 9101, h=20., r=3.9, base=8.6, tr=.165, limbs=13, n=2300), T_ckmaple_b=t("maple", 9102, h=17.5, r=3.2, base=7.4, tr=.125, limbs=12, n=1700), T_ckmaple_c=t("maple", 9103, h=22., r=4.6, base=9.6, tr=.23, limbs=14, n=2900),
 T_ckoak_a=t("oak", 9111, h=21.5, r=4.9, base=9.4, tr=.25, limbs=11, n=2900, ang=(66, 26), natt=.9, wob=.45), T_ckbeech_a=t("hornb", 9121, h=18., r=4.2, base=6.4, tr=.155, limbs=14, n=2400, ang=(70, 28), bark="platan", step=.2, dk=.36), T_ckbeech_b=t("hornb", 9122, h=14.5, r=3.4, base=5.0, tr=.095, limbs=13, n=1600, ang=(72, 30), bark="platan", step=.19, dk=.34),
 T_ckbirch_a=t("birch", 9131, h=17., r=2.7, base=8.2, tr=.105, limbs=13, n=1300), T_ckhem_a=t("spruce", 9141, h=20., r=2.7, base=5.6, tr=.19, n=2600), T_ckhem_b=t("spruce", 9142, h=14., r=2.3, base=3.4, tr=.115, n=1800),
 T_ckpole_a=t("maple", 9151, h=11.5, r=1.8, base=5.6, tr=.052, limbs=10, n=520, dead=30), T_ckpole_b=t("hornb", 9152, h=9.5, r=2.0, base=4.2, tr=.040, limbs=10, n=560, dead=30, bark="platan"),
 T_ckwhip_a=t("hornb", 9161, h=3.9, r=1.35, base=1.0, tr=.017, limbs=9, n=74, ang=(76, 40), dead=6, step=.12, dk=.24, lump=.8), T_ckwhip_b=t("maple", 9162, h=3.7, r=1.05, base=1.7, tr=.015, limbs=7, n=30, ang=(66, 34), dead=4, step=.12, dk=.24, lump=.8), T_ckwhip_c=t("hornb", 9163, h=2.6, r=1.1, base=.7, tr=.012, limbs=8, n=42, ang=(80, 45), dead=4, step=.11, dk=.22, lump=.7))
OPEN = dict(T_ckmaple=.60, T_ckoak=.60, T_ckbeech=.58, T_ckbirch=.72)      # share of the leaf sprays that stay. The generator fills a garden crown; in a wood the light comes through holes
def thin(nm, L):
    """whole boughs without leaves instead of an even haze: holes of about a metre, so sun and sky come through in patches"""
    k = next((v for a, v in OPEN.items() if nm.startswith(a)), None)
    if k is None: return L
    r = np.random.default_rng(len(nm) * 7 + sum(map(ord, nm))); D = r.normal(size=(7, 3)); D *= (6.283 / r.uniform(1.5, 3.4, (7, 1))) / np.linalg.norm(D, axis=1, keepdims=True); f = np.sin(L[:, :3] @ D.T + r.uniform(0, 6.283, 7)).sum(1) + r.normal(0, .5, len(L)); return L[f >= np.quantile(f, 1 - k)]
def join(m):
    """the detailed lower trunk and the plain tube above it are two pieces and do not meet (the smoothing of the trunk's line shortens it): an open ring of about 1 cm at 4.7 m. Here the top of the trunk runs 3 cm into the tube: same surface, bark picture goes on, same tint.
    returns (open gap before mm, step before mm, step after mm, jump of the bark before, tint before)"""
    g = lambda q: int(q[1][0][2] - q[1][0][0]) - 1; V, T, N, U, C, S = m.p[0]; n = g(m.p[0]); V = V.reshape(-1, n, 3).astype(float); c = V[:, :-1].mean(1)
    j = next((i for i, q in enumerate(m.p[1:], 1) if g(q) == 25 and np.linalg.norm(q[0][:24].mean(0) - c[-1]) < .08), None)
    if j is None or n < 30: return None
    Vt, Tt, Nt, Ut, Ct, St = m.p[j]; W = Vt.reshape(-1, 25, 3).astype(float); c0, c1 = W[0, :24].mean(0), W[1, :24].mean(0); ax = (c1 - c0) / np.linalg.norm(c1 - c0); ln = np.linalg.norm(c1 - c0); a = W[0, 0] - c0; r0 = np.linalg.norm(a); a /= r0; b = W[0, 6] - c0; b /= np.linalg.norm(b)
    def on(P):      # the point of the tube's surface at the same height and angle
        h = (P - c0) @ ax; q = P - c0 - h[..., None] * ax; th = (np.arctan2(q @ b, q @ a) / (2 * np.pi) * 24) % 24; i = th.astype(int) % 24; f = (th - np.floor(th))[..., None]; t = np.clip(h / ln, 0, 1)[..., None]
        s = (W[0, i] * (1 - f) + W[0, i + 1] * f) * (1 - t) + (W[1, i] * (1 - f) + W[1, i + 1] * f) * t + ax * np.minimum(h, 0)[..., None]; x = c0 + h[..., None] * ax; d = s - x; return h, s, d / np.linalg.norm(d, axis=-1, keepdims=True)
    gap = lambda P: float(np.abs(((P[-1] - on(P[-1])[1]) * on(P[-1])[2]).sum(-1)).max() * 1000)
    before, open_ = gap(V), float(-on(V[-1])[0].mean() * 1000); h = on(V)[0]; V = V + ax * (np.clip((h + .50) / .47, 0, 1) * (.030 - h[-1].mean()))[..., None]; h, s, d = on(V); w = np.clip((h + .50) / .47, 0, 1); w = (w * w * (3 - 2 * w))[..., None]; V = V * (1 - w) + (s + d * (.0004 - .0016 * np.clip(h / .03, 0, 1))[..., None]) * w
    U = U.copy(); Ut, Ct = Ut.copy(), Ct.copy(); hh = h.mean(1); v0 = np.interp(0, hh, U.reshape(-1, n, 2)[:, 0, 1]); jump = float(Ut[0, 1] - v0); Ut[:, 1] -= jump; k = (C.reshape(-1, n, 4)[-1, :, :3].mean(0) / Ct[:24, :3].mean(0)); Ct[:, :3] *= k
    nu = [float(np.ptp(x)) for x in (U.reshape(-1, n, 2)[0, :, 0], Ut[:25, 0])]; m.p[0] = (V.reshape(-1, 3).astype("f4"), T, N, U, C, S); m.p[j] = (Vt, Tt, Nt, Ut, Ct, St); return round(open_, 1), round(before, 1), round(gap(V), 1), round(jump % 1, 2), round(float(1 / k[1]), 2), nu
def feet(nm, m):
    """FLORA's roots run out straight over flat ground: on a bank they hang in the air. pbuild.py lays roots that follow my ground, so hers go (the flare of the trunk stays). The foot of a birch is dark and cracked, not white paper"""
    g = lambda q: int(q[1][0][2] - q[1][0][0]) - 1
    if g(m.p[0]) >= 30:
        k = 1
        while g(m.p[k]) == 15: k += 1
        cut = sum(len(q[0]) for q in m.p[1:k]); m.p = [m.p[0]] + [(V, T - cut, N, U, C, S) for V, T, N, U, C, S in m.p[k:]]; m.n -= cut
    if g(m.p[0]) >= 30:      # below the join the trunk is only a thin core: the scanned foot (pfeet.py) stands round it, and FLORA's drawn flare would poke through
        n = g(m.p[0]); V, T, N, U, C, S = m.p[0]; W = V.reshape(-1, n, 3).copy(); c = W[:, :-1].mean(1, keepdims=True); r1 = float(np.interp(1.4, c[:, 0, 2], np.hypot(*(W - c)[:, :-1, :2].transpose(2, 0, 1)).mean(1))); h = join_height(r1); k = np.clip((W[..., 2:3] - (h - .14)) / .04, 0, 1); ln = np.linalg.norm((W - c)[..., :2], axis=-1, keepdims=True); core = np.minimum(.25 * r1 / np.maximum(ln, 1e-6), 1); k = core + (1 - core) * k; W[..., :2] = c[..., :2] + (W - c)[..., :2] * k;      # .55 of a drawn flare was still wider than the hollows of the scans
        m.p[0] = (W.reshape(-1, 3).astype("f4"), T, N, U, C, S)
    if "birch" in nm: V, T, N, U, C, S = m.p[0]; C = C.copy(); w = np.clip((.62 - V[:, 2] + .16 * np.sin(V[:, 0] * 41 + V[:, 1] * 33 + V[:, 2] * 9) + .10 * np.sin(np.arctan2(V[:, 1], V[:, 0]) * 7 + V[:, 2] * 14)) / .42, 0, 1); w = (w * w * (3 - 2 * w))[:, None]; C[:, :3] *= 1 - w + w * np.array([.24, .20, .16]); m.p[0] = (V, T, N, U, C, S)
def one(q):
    nm, (base, ov) = q; m, pl, inf = trees.tree(base, 0, ov, .016 if ov["tr"] > .09 else .012 if ov["tr"] > .03 else .02); print(nm, "join", join(m), flush=True); feet(nm, m); fl.write(nm, {nm: m}); J, b = [], []
    for p in sorted(pl): L = thin(nm, pack.trs(pl[p])); b.append(L); J.append([p, len(L)])
    np.concatenate(b).tofile(f"{fl.OUT}/{nm}.pl"); inf["parts"] = J; json.dump(inf, open(f"{fl.OUT}/{nm}.pl.json", "w")); return nm, inf
# brown leaves: colours of a floor that has lain for a winter (linear .05-.20), few still tan. (texture, length, tint on the 4x stored picture)
DEADM = R + "/assets/creek/crk_mapledead.jpg"
def deadmaple():
    """the maple leaf scan as it looks after a winter: only its veins and shading stay, the green goes (tinting the green one brown left violet leaves)"""
    import cv2; a = cv2.imread(f"{R}/assets/flora/tex/FL_maple_col.jpg").astype(np.float32) / 255; l = a @ np.array([.10, .62, .28], np.float32); b = cv2.GaussianBlur(l, (0, 0), 60); k = np.clip(l / np.maximum(b, .05), .45, 1.9); r = np.random.default_rng(3); sp = lambda s: (lambda q: (q - q.mean()) / q.std())(cv2.resize(cv2.GaussianBlur(r.normal(size=(512, 512)).astype(np.float32), (0, 0), s), (l.shape[1], l.shape[0]), interpolation=cv2.INTER_CUBIC))
    m = 1 / (1 + np.exp(-(sp(9) * 1.2 + sp(2.5) * .6))); c = np.array([70, 105, 160], np.float32)[None, None] * (1 - m[..., None]) + np.array([48, 70, 112], np.float32)[None, None] * m[..., None]; cv2.imwrite(DEADM, np.clip(c * k[..., None] ** .8 * (1 + .06 * sp(1.2))[..., None], 0, 255).astype(np.uint8), [1, 93])
def tone(key, want):
    from PIL import Image; a = np.asarray(Image.open(DEADM if key == "maple" else f"{R}/assets/flora/tex/FL_{key}_col.jpg").convert("RGB").resize((256, 256)), float) / 255; a = np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).reshape(-1, 3); return tuple(np.array(want) / np.median(a, 0))
def lain(s, keys, n, area, twigs, dark=.0):
    """small.fallen, but as leaves lie after a winter: flat, pressed on each other, only some still curled"""
    S = small; r = S.R(s); mb = S.MB(); g = np.clip(r.normal(0, area * .27, (n, 2)), -area * .8, area * .8) if s % 2 else r.uniform(-area / 2, area / 2, (n, 2)); w = r.choice(len(keys), n); cu = r.random(n) < .22
    for i, (k, sz, c) in enumerate(keys):
        for up in (0, 1):
            m = (w == i) & (cu == bool(up)); q = int(m.sum())
            if not q: continue
            p = np.concatenate([g[m], r.uniform(.002, .014 + .016 * up, (q, 1))], 1); az = r.uniform(0, 6.28, q); d = np.stack([np.cos(az), np.sin(az), r.normal(0, .05 + .10 * up, q)], 1); C = np.array(c)[None] * np.exp(r.normal(-dark, .30, (q, 1))) * np.exp(r.normal(0, .05, (q, 3))); S.leaves(mb, r, k, p, d, S.nrm(S.UPV + r.normal(0, .12 + .20 * up, (q, 3))), sz * np.clip(np.exp(r.normal(-.16, .34, q)), .30, 1.30), C, lod="hi", curl=.30 + .6 * up, fold=.12 + .33 * up, wav=.16 + .06 * up)
    q = twigs; p = np.concatenate([r.uniform(-area / 2, area / 2, (q, 2)), r.uniform(.004, .014, (q, 1))], 1); d = np.stack([r.normal(size=q), r.normal(size=q), r.normal(0, .06, q)], 1); P = S.grow(r, p, d, r.uniform(.06, .34, q), 6, 0., .12); P[..., 2] = np.clip(P[..., 2], .003, .03); S.tubes(mb, P, np.linspace(1, .4, 6)[None] * r.uniform(.0012, .0035, (q, 1)), 4, S.colr(r, q, S.V_(.13, .10, .075), .3), "bark"); return S.out(mb, .12)      # dead leaves let little light through, or the floor turns green
def leaves():
    deadmaple()
    OA, OB, BE = ("oakd", .102, tone("oakd", (.142, .099, .064))), ("oakdry", .106, tone("oakdry", (.180, .134, .090))), ("dead", .064, tone("dead", (.124, .081, .048))); MB, MC = ("maple", .084, tone("maple", (.158, .106, .066))), ("maple", .072, tone("maple", (.088, .058, .037))); BT = ("dead", .075, tone("dead", (.225, .172, .115))); o = {}
    for i in range(5): o[f"L_ckfloor_{'abcde'[i]}"] = lain(9200 + 2 * i, [(OA, MB, BE, MC, OB, BE), (MB, BE, MC, BE, OA, BT), (BE, BE, MC, OA, BT, MB), (OA, OB, MC, MB, BE, MC), (MB, MC, BE, OB, OA, BE)][i], 330, 1.18, 11, .10)
    for i in range(3): o[f"L_ckdrift_{'abc'[i]}"] = lain(9221 + 2 * i, [(OA, MB, BE), (BE, MC, BT), (MB, OB, BE)][i], 150, .78, 6, .05)
    for i in range(5): o[f"L_ckfew_{'abcde'[i]}"] = lain(9240 + 2 * i, [(OA, BE), (MB, BT), (BE, BT), (OB, MB), (MC, BE)][i], (9, 7, 12, 5, 8)[i], .85, (3, 5, 2, 6, 3)[i])
    for i in range(6): o[f"L_ckbit_{'abcdef'[i]}"] = lain(9260 + 2 * i, [(OA, MB, BE, MC, OB, BE), (MB, BE, MC, BE, OA, BT), (BE, BE, MC, OA, BT, MB), (OA, OB, MC, MB, BE, MC), (MB, MC, BE, OB, OA, BE), (BE, OA, MC, BE, MB, OB)][i], 46, .44, 2, .10)      # hand sized pieces for uneven ground: a big mat would hang in the air there
    fl.write("small_ck", o)
if __name__ == "__main__":
    a = sys.argv[1:] or ["trees", "leaves"]; t0 = time.time()
    if "leaves" in a: leaves()
    for x in a:
        if x.startswith("trees"):
            from concurrent.futures import ProcessPoolExecutor; w = x[6:].split(",") if ":" in x else [""]; L = [q for q in TREES.items() if any(k in q[0] for k in w)]
            with ProcessPoolExecutor(2) as ex: [print(nm, {k: v for k, v in i.items() if k != "parts"}, flush=True) for nm, i in ex.map(one, L)]
    print(f"{time.time()-t0:.0f}s")
