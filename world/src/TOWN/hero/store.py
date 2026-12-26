"""The STORE patch in front: grocer, dime store on its left, shoe repair on its right (both seen from the street), and what stands on the pavement. Own area HS_TOWN, level comes into Test_HERO_STORE by itself.
./bl.sh - ../../world/src/TOWN/hero/store.py [parts: grocer dime cobbler walk] [look=cam,cam] [cams=file]"""
import sys, time; sys.path[:0] = [r"C:/Backyard/world/src/TOWN", r"C:/Backyard/world/src/TOWN/hero"]
from props import *; sys.path[:0] = [r"C:/Backyard/world/src/TOWN/hero", r"C:/Backyard/world/src/TOWN"]          # again, because unreal/tools has a build.py too
import kit, hmats as mats, bw, inside, build, display, special, peel as flakes; from bw import *
inside.GLOBE = ("satin", (.80, .77, .69)); G = plan.surface if hasattr(plan, "surface") else plan.z; T0 = time.time(); AREA = "HS_TOWN"
B = {b.id: b for b in block.LIST}; GR_, DI = B["grocer"], B["dime"]
CO = block.Bld("cobbler", 103.8, 112.2, "S", 13, (4.05,), style="corbel", brick="brown", front="center", trade="shoes", name="Shoe Repair", no="126", yr=1924, paint="oxblood"); CO.nb = (GR_.top, 0); GR_.nb = (DI.top, CO.top); GR_.k["own"] = "R"; CO.k["own"] = "R"
# ---------- old paints. first number = top coat, linear
mats.paint("pgreen", (.014, .036, .024), old=(.30, .25, .15), keep=.09, chalk=.16, gloss=.60, scan=True); mats.paint("pgreeni", (.017, .040, .027), old=(.27, .22, .14), under="metal", keep=.10, chalk=.18, gloss=.62)
mats.paint("pcream", (.50, .44, .33), old=(.16, .20, .16), keep=.15, foot_h=.10, scan=True); mats.paint("pwhite", (.60, .58, .52), old=(.40, .36, .26), keep=.13, foot_h=.10, scan=True)
mats.paint("pbrown", (.050, .021, .014), old=(.27, .23, .16), keep=.10, chalk=.16, gloss=.60, scan=True); mats.paint("ired", (.112, .017, .014), old=(.36, .30, .21), under="metal", keep=.045, chalk=.20)
mats.paint("pgreend", (.014, .036, .024), old=(.30, .25, .15), keep=.09, chalk=.16, gloss=.60, hand=(.905, 1.07), scan=True); mats.paint("inavy", (.020, .036, .075), old=(.24, .25, .24), under="metal", keep=.075, chalk=.42, gloss=.62); mats.paint("igreen", (.020, .058, .036), old=(.30, .28, .20), under="metal", keep=.080, chalk=.38, gloss=.62); mats.paint("imaroon", (.135, .022, .018), old=(.34, .30, .24), under="metal", keep=.080, chalk=.34, gloss=.60)
mats.paint("imint", (.062, .140, .130), old=(.46, .43, .36), under="metal", keep=.055, chalk=.30, gloss=.62); mats.paint("icream", (.46, .41, .31), old=(.13, .18, .15), under="metal", keep=.07, chalk=.2); mats.paint("iblack", (.022, .024, .024), old=(.06, .11, .09), under="metal", keep=.12, chalk=.3); mats.paint("iyel", (.50, .30, .04), old=(.40, .06, .03), under="metal", keep=.14, chalk=.35)
flakes.coat("coatg", (.0215, .0350, .0265), (.27, .23, .15)); flakes.coat("coatb", (.0520, .0250, .0180), (.25, .215, .155)); kit.PEEL = flakes.PEEL          # flakes that really lift: sills, door posts, the lock side of the door
MD["ply2"] = mats.ph2("plywood", 1.5, tint=(.62, .60, .58), var=.1); MD["alu"] = lambda nm: uemat.flat(nm, (.80, .80, .78), rough=.40, metal=.9, var=.12); MD["lead"] = fl(.6, 1.); MD["paper"] = fl(.9)
for k, c in (("glassd", (.80, .82, .78)), ("glassp", (.62, .70, .62))): MD[k] = (lambda k, c: lambda nm: uemat.glass(nm, rough=.02, col=c))(k, c)
def dirty(nm, k, tex=None):
    m = uemat.glass(nm, rough=.02); m["own"] = json.dumps(dict(num=dict(dirt=k), **(dict(tex=dict(dirt_tex=tex)) if tex else {}))); return m
MD["glass"] = lambda nm: dirty(nm, 1., RT + "/assets/town/shopglass.png"); MD["glassd"] = lambda nm: dirty(nm, 1.8, RT + "/assets/town/shopglass.png"); MD["glassh"] = lambda nm: dirty(nm, 1.4, RT + "/assets/town/doorglass.png")
kit.isg = isg = lambda k: k.startswith("glass"); kit.isb = isb = lambda k: k in mats.BAKED; kit.LAST = []
def cull(m, W=1., room=False):
    """painted faces nobody can see from the street (or from inside, room=True) get a plain colour instead of a baked picture. They stay as geometry: shadows and no holes"""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    V = np.concatenate(m.V); P = [q for F, U, mt, sm in m.F if not isg(mt) and not mt.startswith("brick") for q in F.tolist()]; T = BVHTree.FromPolygons(V.tolist(), P); n0 = n1 = 0; a0 = a1 = 0.; add = []
    E = [(x, y, z) for x in np.linspace(-6, W + 6, 15) for y in (-.35, -1.3, -3.6, -9., -15.) for z in (.7, 1.65)] + [(W / 2 + d, y, z) for d in (-.3, .3) for y in (.15, .6, 1.05) for z in (.6, 1.2, 1.7)] + ([(x, y, z) for x in np.linspace(.6, W - .6, 6) for y in (2., 4.5, 8.) for z in (1.1, 1.7)] if room else []); E = np.array(E)[np.random.default_rng(1).permutation(len(E))]
    for i, (F, U, mt, sm) in enumerate(m.F):
        if not isb(mt) or mt in mats.CLOTH: continue          # cloth is seen from both sides
        Q = V[F]; no = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]) if F.shape[1] == 3 else np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); ar = np.linalg.norm(no, axis=1); no = no / (ar[:, None] + 1e-12); c = Q.mean(1); keep = np.ones(len(F), bool)
        for j in range(len(F)):
            n = no[j]; S = [c[j]] + ([c[j] + (q - c[j]) * .9 for q in Q[j]] if ar[j] > 1e-3 else []); ok = False
            for s in S:
                d = E - s; l = np.linalg.norm(d, axis=1); d = d / l[:, None]; o = Vector(s + n * .0008)
                for q in np.nonzero(d @ n > .02)[0]:
                    if T.ray_cast(o, Vector(d[q]), l[q])[0] is None: ok = True; break
                if ok: break
            keep[j] = ok
        n0 += len(F); n1 += int(keep.sum()); a0 += ar.sum() / 2; a1 += ar[keep].sum() / 2; m.F[i] = (F[keep], U[keep], mt, sm)
        if not keep.all(): add.append((Q[~keep], U[~keep], mt))
    m.F = [f for f in m.F if len(f[0])]; T_ = m.T; m.T = np.eye(4)
    for Q, U, mt in add: k = Q.shape[1]; m.add(Q.reshape(-1, 3), np.arange(len(Q) * k).reshape(-1, k), "hid", uv=U.reshape(-1, k, 2), col=np.array(mats.BAKED[mt]) * .7)
    m.T = T_; print("cull faces", n0, "->", n1, "m2", round(a0, 1), "->", round(a1, 1), f"{time.time() - T0:.0f}s", flush=True)
HW, DK = dict(grocer=(GR_.W, True), dime=(DI.W,), cobbler=(CO.W,)), dict(dime=(1.6, 1., 1., .5)); kit.HW, kit.DK = HW, DK          # width of a front and whether one also looks at it from inside; picture detail of entrance, foot, front, upper floors
RECESS, NEAR = {}, dict(bicycle=1.4, news0=1.5, news1=1.5, news2=1.5, letterbox=1.4)
kit.RECESS, kit.NEAR = RECESS, NEAR
def _f(m, name, mw=None, solo=False, **k):
    """three objects: scanned tiles, baked paint, glass. The exporter cannot mix tiles with baked materials in one mesh"""
    any(isb(f[2]) for f in m.F) and cull(m, *HW.get(name, (1., True))); Z = np.concatenate(m.V)[:, 2] if m.V else np.zeros(0); LAST[:] = []; sub = []                      # pieces of at most one 4096 picture, less detail above 3.36 m
    XX = np.concatenate(m.V)[:, 0] if m.V else np.zeros(0); re_ = RECESS.get(name); near = name.startswith("door_") or name in NEAR; inr = lambda f: re_ is not None and re_[0] < XX[f[0].ravel()].mean() < re_[1]
    dk = DK.get(name, (1.6, 1.5, 1., .5))
    for tag, k_, ok in ((("_paint", NEAR.get(name, 2.2), lambda z, f: True),) if near else (("_paint_in", dk[0], lambda z, f: z <= 3.36 and inr(f)), ("_paint_low", dk[1], lambda z, f: z <= .82 and not inr(f)), ("_paint", dk[2], lambda z, f: .82 < z <= 3.36 and not inr(f)), ("_paint_up", dk[3], lambda z, f: z > 3.36))):      # the entrance and what one stands beside get finer pictures
        # .50 below and not more: one piece over .62 of a 4096 sheet gets an 8192 sheet, four times the memory
        fs = [f for f in m.F if isb(f[2]) and ok(Z[f[0].ravel()].mean(), f)]
        if not fs: continue
        X = np.concatenate(m.V)[:, 0]; Vv = np.concatenate(m.V); ar = np.array([sum(np.linalg.norm(np.cross(Vv[F[:, 1]] - Vv[F[:, 0]], Vv[F[:, 2]] - Vv[F[:, 0]]), axis=1) * (.5 if F.shape[1] == 3 else 1.)) for F, *_ in fs]); xm = np.array([X[f[0].ravel()].mean() for f in fs]); n = max(1, math.ceil(ar.sum() * (640 * k_) ** 2 / (4096 ** 2 * .50))); o_ = np.argsort(xm); g_ = np.minimum((np.cumsum(ar[o_]) / ar.sum() * n - 1e-6).astype(int), n - 1)
        for i in range(n): p = M(); p.V, p.C = m.V, m.C; p.F = [fs[j] for j in o_[g_ == i]]; t_ = tag + (f"_{i}" if n > 1 else ""); LAST.append(obj(name + t_, p.data(f"{AR}_{name}{t_}"), mw, solo, dens_k=k_, **k)); sub.append(round(float(ar[o_][g_ == i].sum()), 1))
    print("paint m2", name, sub)
    pe = [f for f in m.F if f[2] in PEEL]
    if pe: p = M(); p.V, p.C, p.F = m.V, m.C, pe; LAST.append(obj(name + "_peel", p.data(f"{AR}_{name}_peel"), mw, solo, ue_prec=8, **k)); print("peel tris", name, p.tris())          # its own object: flakes of half a millimetre need the fine grid
    S = [f for f in m.F if not isg(f[2]) and not isb(f[2]) and f[2] not in PEEL]; nt = sum(len(F) * (F.shape[1] - 2) for F, *_ in S); n = 1 if solo else max(1, math.ceil(nt / 420000)); a = None
    if n > 1:
        X = np.concatenate(m.V)[:, 0]; C = [X[f[0]].mean(1) for f in S]; q_ = np.quantile(np.concatenate(C), np.linspace(0, 1, n + 1)[1:-1])
        for i in range(n): p = M(); p.V, p.C = m.V, m.C; p.F = [(F[w], U[w], mt, sm) for (F, U, mt, sm), c in zip(S, C) for w in [np.searchsorted(q_, c) == i] if w.any()]; o = obj(f"{name}_s{i}", p.data(f"{AR}_{name}_s{i}"), mw, solo, **k); a = a or o
    else: a = obj(name, m.data(f"{AR}_{name}", lambda q: not isg(q) and not isb(q)), mw, solo, **k)
    g = obj(name + "_glass", m.data(f"{AR}_{name}_glass", isg), mw, solo, **k); return a, g
kit.cull = cull; kit.GR_, kit.DI, kit.CO = GR_, DI, CO; kit.math = math; MD["hid"] = fl(.8); kit.finish.__code__ = _f.__code__
for e in [q for k in ("red", "soft", "worn", "buff") for q in LIB[k]]:                      # how much paint is left on a face, see bricks_tex.py
    c, r = int(e[0] * 8 + .02), int(round((1 - e[3]) * 4096 / 144)); LIB.setdefault("paint" + str((r * 8 + c) % 5), []).append(e)
LIB["p_much"] = LIB["paint0"] + LIB["paint1"]; LIB["p_some"] = LIB["paint2"] + LIB["paint3"]; LIB["p_little"] = LIB["paint4"]
for a_, b_ in (("much", (0, 1)), ("some", (2, 3)), ("little", (4,))): LIB["q_" + a_] = [e for b in b_ for e in LIB["paint" + str((b - 2) % 5)]]      # second paint library: amounts shifted by two
def drawp(lay, m, dirt, **k):
    """painted bricks: half of them out of each paint library"""
    r = np.random.default_rng(len(lay.L)); A, B = Lay(int(r.integers(1e6))), Lay(int(r.integers(1e6)))
    for e in lay.L: (A if r.random() < .5 else B).L.append(e)
    B.L = [e[:7] + (e[7].replace("p_", "q_"), e[8]) for e in B.L]; A.draw(m, dict(p_much=1), None, dirt, mt="bricksp", **k); B.draw(m, dict(q_much=1), None, dirt, mt="bricksq", **k)
W1 = lambda P, f, s: fb(P, f, s, 3)
ex = lambda d, k: np.exp(-np.maximum(d, 0) / k)
box01 = lambda x, a, b, s=.05: np.clip((x - a) / s + .5, 0, 1) * np.clip((b - x) / s + .5, 0, 1)
def bd(m, x0, x1, y0, y1, z0, z1, mt, rg, w=.12, d=.15, b=.004, grain=None, j=0.):
    """one painted board: w wear, d dirt, j = how far it is out of true"""
    if j: a = rg.normal(0, j, 4); y0 += a[0]; y1 += a[0]; z0 += a[1] * .5; z1 += a[2] * .5
    m.box(x0, x1, y0, y1, z0, z1, mt, (np.clip(w + rg.normal(0, .06), 0, 1), np.clip(d + rg.normal(0, .05), 0, 1), rg.random()), b=b, grain=grain)
def strip(m, prof, path, mt, rg, w=.12, d=.15, step=.5, **k): m.sweep(prof, path, mt, (w, d, rg.random()), step=step, cap=True, sm=False, **k)
def pane(m, x0, x1, z0, z1, y, mt="glass", old=0., n=(6, 6), seed=0, tilt=.0012, flip=None):
    """glass that is not a mirror: drawn glass of before 1920 is wavy (old=1), later plate is only out of true"""
    rg = RG(seed); u, v = np.meshgrid(np.linspace(0, 1, n[0] + 1), np.linspace(0, 1, n[1] + 1)); u, v = u.ravel(), v.ravel(); e = rg.normal(0, tilt, 4); P = np.c_[x0 + (x1 - x0) * u, np.zeros(len(u)), z0 + (z1 - z0) * v]; P[:, 1] = y + e[0] * u + e[1] * v + e[2] * u * v + old * .0026 * (fb(P * [1.3, 1, .45], 7., seed) - .5) + .0008 * (fb(P, 2., seed + 3) - .5); fl_ = rg.random() < .5 if flip is None else flip; m.add(P, gridf(n[0] + 1, n[1] + 1), mt, uv=np.c_[1 - u if fl_ else u, v], sm=True)          # uv 0..1 over the pane: LIGHT's dust and dried rain follow it
def slab(m, yz, x0, x1, mt, col=(1, 1, 1), y=0.):
    """as facade.slab, but the grain of painted wood runs along x"""
    p = np.asarray(yz, float) + [y, 0]; n = len(p); ar = .5 * sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n)); p = p if ar >= 0 else p[::-1]; k = max(1, int((x1 - x0) / .5)); X = np.linspace(x0, x1, k + 1); A, B = np.c_[np.full(n, x0), p], np.c_[np.full(n, x1), p]; m.poly(B, mt, col); m.poly(A[::-1], mt, col); al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[p, p[:1]], axis=0), axis=1))]
    for i in range(n): j = (i + 1) % n; V = np.r_[np.c_[X, np.tile(p[i], (k + 1, 1))], np.c_[X, np.tile(p[j], (k + 1, 1))]]; uv = np.r_[np.c_[np.full(k + 1, al[i]), X], np.c_[np.full(k + 1, al[i + 1]), X]]; m.add(V, [(q, q + k + 1, q + k + 2, q + 1) for q in range(k)][:] if False else [(q, q + k + 1, q + k + 2, q + 1) for q in range(k)], mt, uv=uv, col=col)
def drape(m, x0, x1, zt, zb, y, rg, col=(.33, .30, .245), folds=7, pull=0., amp=.030):
    """a curtain that has hung for years: folds of different width, thrown together at the rod, hem out of level, dust and a brown foot. pull -1..1 gathers it to one side lower down"""
    nx, nz = folds * 12 + 1, 22; u, t = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz)); u, t = u.ravel(), t.ravel(); w = np.r_[0, np.cumsum(rg.uniform(.45, 1.7, folds))]; w /= w[-1]; ph = np.interp(u, w, np.arange(folds + 1)) * 2 * np.pi; hm = rg.normal(0, .5, folds + 1); a_ = np.interp(u, w, rg.uniform(.45, 1.25, folds + 1)); a = amp * a_ * (.40 + .60 * np.clip(t * 1.6, 0, 1)); d = np.sin(ph + .5 * np.sin(t * 3.1 + rg.uniform(0, 6)) * np.interp(u, w, hm) + .35 * np.sin(2 * ph + 1.3)); g = 1 - abs(pull) * .45 * np.sin(np.clip(t * 1.15, 0, 1) * np.pi * .62) ** 2; x = (x0 + (x1 - x0) * u * g) if pull <= 0 else (x1 - (x1 - x0) * (1 - u) * g); x = x + .010 * np.cos(ph) * t; hem = np.interp(u, w, rg.normal(0, .012, folds + 1)); V = np.c_[x, y + a * d, zt + (zb + hem - zt) * t - .014 * np.sin(np.pi * ((u * 5) % 1)) * (1 - t) ** 3]
    c = np.array(col) * (.62 + .38 * np.clip(.5 - .5 * d, 0, 1))[:, None] * (1 - .30 * np.clip(fb(V * [1, .3, .5], 3.1, int(rg.integers(999))) * 1.7 - .5, 0, 1))[:, None]; f = np.exp(-(1 - t) / .06)[:, None] * .55; c = c * (1 - f) + np.array((.12, .085, .05)) * f; m.add(V, gridf(nx, nz)[:, ::-1], "linen", uv=np.c_[u * abs(x1 - x0) * 1.7, V[:, 2]], col=c, sm=True); m.tube([(x0 - .03, y, zt + .01), (x1 + .03, y, zt + .012)], .006, "iblack", (.5, .6, .3), n=6)
def rollblind(m, x0, x1, zt, zb, y, rg, col=(.40, .35, .245)):
    """oiled cloth, yellow with age, not pulled down straight, a tear at the hem"""
    n, k = 25, 14; u, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k)); u, t = u.ravel(), t.ravel(); tl = rg.normal(0, .012); z = zt + (zb + tl * (u - .5) * 2 - zt) * t; z = np.where((t > .999) & (np.abs(u - .78) < .05), z + .05, z); V = np.c_[x0 + (x1 - x0) * u, y + .006 * np.sin(u * 7 + t * 3) * t + .010 * (fb(np.c_[u * 2, 0 * u, t * 2], 1.5, 7) - .5), z]; st = np.clip(fb(V, 2.4, int(rg.integers(999))) * 2.2 - .95, 0, 1); c = np.array(col) * (1 - .22 * np.abs(2 * u - 1) ** 3 - .45 * st - .12 * (t < .1))[:, None]; m.add(V, gridf(n, k)[:, ::-1], "matte", col=c, sm=True); m.tube([(x0 - .01, y + .02, zt), (x1 + .01, y + .02, zt)], .018, "matte", np.array(col) * .7, n=10); m.box(x0 + .01, x1 - .01, y - .003, y + .006, zb - .012 + tl * 0, zb + .008, "matte", np.array(col) * .8, b=.001); m.tube([((x0 + x1) / 2, y, zb), ((x0 + x1) / 2 + .004, y, zb - .13)], .0012, "linen", (.4, .37, .3), n=4)
def putty(m, x0, x1, z0, z1, y, mt, rg, s=.011):
    """the grey fillet round a pane, broken away here and there"""
    for a, b in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); d = (b - a) / L; nn = np.array([-d[1], d[0]]); k = max(1, int(L / .22))
        for i in range(k):
            if rg.random() < .09: continue
            p, q = a + d * L * i / k, a + d * L * (i + 1) / k; h = s * rg.uniform(.92, 1.06); m.quad((p[0], y - s * .9, p[1]), (q[0], y - s * .9, q[1]), (q[0] + nn[0] * h, y - .0005, q[1] + nn[1] * h), (p[0] + nn[0] * h, y - .0005, p[1] + nn[1] * h), mt, (.42, .5, rg.random()))
# ---------- sash windows in deep brick openings
def sash(m, bm, q, mt, rg, lights=(2, 2), room=None, open_=0., y=.105, seed=0, curt=None, flip=1):
    """q = opening as in bw. lights = panes across in the upper and lower sash"""
    x0, x1, z0, z1, r = q["x0"], q["x1"], q["z0"], q["z1"], q.get("rise", 0); w, h = x1 - x0, z1 - z0; xm = (x0 + x1) / 2; f = .052
    for a, b in ((x0 + .002, x0 + f), (x1 - f, x1 - .002)): bd(m, a, b, y, y + .11, z0, z1 + (r * .25), mt, rg, .22, .25)
    bd(m, x0, x1, y - .012, y + .12, z0 - .002, z0 + .036, mt, rg, .62, .45)                       # wooden sill: takes the rain
    if r: x = np.linspace(x0 + .003, x1 - .003, 17); zz = arch(x0, x1, z1, r, x) - .003; pt_ = np.array([(x0 + .003, z1 - .055), (x1 - .003, z1 - .055)] + list(zip(x[::-1], zz[::-1]))); m.poly(np.c_[pt_[:, 0], np.full(len(pt_), y - .002), pt_[:, 1]], mt, (.14, .35, rg.random()), uv=pt_[:, ::-1]); m.box(x0 + .003, x1 - .003, y - .012, y + .02, z1 - .062, z1 - .04, mt, (.25, .3, rg.random()), b=.004)
    else: bd(m, x0, x1, y, y + .11, z1 - .055, z1, mt, rg, .18, .3)
    mid = (z0 + z1) / 2 - .01; tilt = rg.normal(0, .004)
    for s, (yy, a, b) in enumerate(((y + .014, mid - .018, z1 - .055), (y + .054, z0 + .036 + open_, mid + .020 + open_))):
        X0, X1 = x0 + f, x1 - f; t = .044; bt = .072 if s else .036; dz = tilt if s else 0
        bd(m, X0, X0 + t, yy, yy + .036, a, b, mt, rg, .16, .2); bd(m, X1 - t, X1, yy, yy + .036, a, b, mt, rg, .16, .2); bd(m, X0 + t, X1 - t, yy + .001, yy + .035, a + dz, a + bt, mt, rg, .40 if s else .22, .35); bd(m, X0 + t, X1 - t, yy + .001, yy + .035, b - .038, b, mt, rg, .16, .25)
        n = lights[s]; c = [X0 + t + (X1 - X0 - 2 * t) * i / n for i in range(n + 1)]
        for i in range(1, n): m.box(c[i] - .010, c[i] + .010, yy + .003, yy + .033, a + bt, b - .038, mt, (.2, .25, rg.random()), b=.004)
        for i in range(n): p0, p1 = c[i] + (.010 if i else 0), c[i + 1] - (.010 if i < n - 1 else 0); new = rg.random() < .28; pane(m, p0 - .003, p1 + .003, a + bt - .003, b - .035, yy + .017, "glassd", old=0. if new else 1., seed=seed * 9 + s * 3 + i, tilt=.0016); putty(m, p0, p1, a + bt, b - .038, yy + .017, mt, rg)
    if room is not None: rooms()[room].put(bm @ m.T @ Tm(xm, y - .02, z0, s=(w * flip, 1, (h + r * .6) / 1.9)), ue_col=0, ue_shadow=1)
def wsill(m, q, rg, mt="limestone", col=(.60, .58, .53), h=.105, out=.07):
    """stone sill of one or two pieces, edges knocked off, out of level"""
    a, b = q["x0"] - .10, q["x1"] + .10; T = Tm((a + b) / 2, 0, q["z0"] - h / 2, ry=rg.normal(0, .25)); m.push(T); w = (b - a) / 2; V = np.array([[x, y, z] for x in np.linspace(-w, w, 15) for y, z in ((.12, -h / 2), (-out + .012, -h / 2), (-out, -h / 2 + .012), (-out, h / 2 - .014), (-out + .014, h / 2), (.12, h / 2 + .012))]); k = fb(V, 14., int(rg.integers(999)), 2) - .5; V[:, 1] += np.where(V[:, 1] < 0, .016 * k + np.clip(k - .22, 0, 1) * .10, 0); V[:, 2] += np.where(V[:, 1] < .05, .008 * k, 0); n = 15; F = [(i * 6 + j, i * 6 + j + 1, (i + 1) * 6 + j + 1, (i + 1) * 6 + j) for i in range(n - 1) for j in range(5)]; F = np.array(F)[:, ::-1]
    c = np.array(col) * (1 - .55 * np.clip(fb(V, 5., 3) * 1.3 - .35, 0, 1) - .18 * (V[:, 2] < 0))[:, None]; m.add(V, F, mt, col=c, sm=True); [m.fan(V[s:s + 6] if s else V[:6][::-1], mt, c[0]) for s in (0, (n - 1) * 6)]; m.pop()
def jambs(m, q, y1=.13, col=(.6, .55, .47)):
    """mortar behind the brick returns of an opening"""
    a, b, z0, z1, r = q["x0"] - .006, q["x1"] + .006, q["z0"], q["z1"], q.get("rise", 0); c = np.array(col) * .7
    m.quad((a, .01, z0), (a, y1, z0), (a, y1, z1), (a, .01, z1), "mortar", c); m.quad((b, y1, z0), (b, .01, z0), (b, .01, z1), (b, y1, z1), "mortar", c)
    x = np.linspace(a, b, 13); z = arch(a, b, z1, r, x) + .008; m.add(np.r_[np.c_[x, 0 * x + .01, z], np.c_[x, 0 * x + y1, z]], gridf(13, 2)[:, ::-1], "mortar", col=c)
def crs(lay, x0, x1, z, out=0., l=BL, h=BH, gap=0, off=0., tone=1., rg=None, drop=0.):
    """one course that stands out. gap=1: every other brick is missing (dentils)"""
    p = l + J; n = int(round((x1 - x0) / p)); p = (x1 - x0) / n
    for i in range(n):
        if gap and i % 2: continue
        if drop and lay.rg.random() < drop: continue
        lay.add(x0 + (i + .5) * p, z, p - J, h, -out + lay.rg.normal(0, .0016), lay.rg.normal(0, .3), head=l < .13, tone=tone)
def coping(m, x0, x1, y0, y1, z, rg, mt="limestone", h=.075, col=(.54, .52, .475), l=.95, miss=()):
    n = max(1, int(round((x1 - x0) / l))); w = (x1 - x0) / n
    for i in range(n):
        if i in miss: m.box(x0 + i * w, x0 + (i + 1) * w, y0 + .03, y1 - .02, z, z + .022, "cement", (.5, .5, .5), b=.01); continue
        c = np.array(col) * rg.uniform(.62, 1.1); m.push(Tm(x0 + (i + .5) * w, (y0 + y1) / 2 + rg.normal(0, .004), z + h / 2, rz=rg.normal(0, .35), ry=rg.normal(0, .35))); a, b = w / 2 - .004, (y1 - y0) / 2; m.box(-a, a, -b, b, -h / 2, h / 2, mt, c, b=.012); m.pop()
def warpall(m, f):
    for i, V in enumerate(m.V): m.V[i] = f(V)
def finish2(m, name, bm, f=None, **k):
    if f is not None: warpall(m, f)
    a, g = finish(m, name, bm, **k); return a, g
def runs(P, x, z, w=.05, l=.7, seed=0):
    """what runs down from a point: 0..1"""
    d = z - P[:, 2]; ww = w * (.6 + .5 * np.clip(d / l, 0, 1)); xx = x + .02 * np.sin(P[:, 2] * 7 + seed); return (d > -.01) * np.exp(-((P[:, 0] - xx) / ww) ** 2) * np.exp(-np.maximum(d, 0) / l) * (.65 + .7 * vn(P * [1, 0, .3], 22., seed))
def soil(tint=(1, 1, 1), top=8.4, sills=(), rust=(), damp=(), pale=(), seed=0, k=1., base=0., low=.5):
    """colour of a wall over its surface. sills (x0, x1, z), rust (x, z, l), damp (x, w), pale (x0, x1, z0, z1)"""
    tint = np.array(tint, float)
    def f(P):
        n = W1(P, .45, seed); f1 = W1(P, 2.3, seed + 5); g = 1 - .42 * k * (n - .38) - .22 * k * (f1 - .5)
        so = ex(top - P[:, 2], .55) * (.35 + .9 * vn(P * [1, 0, .12], 2.6, seed + 2)); g = g * (1 - .62 * k * np.clip(so, 0, 1))
        s = np.zeros(len(P))
        for a, b, z in sills:          # only where this sill can drip: big walls have a million points
            d = z - P[:, 2]; I = np.nonzero((d > -.02) & (d < 6.5) & (P[:, 0] > a - .4) & (P[:, 0] < b + .4))[0]
            if not len(I): continue
            Q, d = P[I], d[I]; t = np.maximum(runs(Q, a, z, .055, .75, seed + 1), runs(Q, b, z, .055, .95, seed + 2)); s[I] = np.maximum(s[I], np.maximum(t, .5 * (d > -.01) * box01(Q[:, 0], a, b, .1) * ex(d, .35) * (.3 + vn(Q * [1, 0, .1], 14., seed + 4))))
        g = g * (1 - .62 * k * np.clip(s, 0, 1)); g = g * (1 - low * k * np.clip(ex(P[:, 2] - base, .35) * (.4 + f1), 0, 1)); c = tint * g[:, None]
        for x, w in damp: q = np.exp(-((P[:, 0] - x) / (w * (.6 + .8 * vn(P * [0, 0, 1], 1.4, seed + 7)))) ** 2)[:, None] * .55; c = c * (1 - q * np.array([.80, .62, .78]))
        for x, z, l in rust: q = np.clip(runs(P, x, z, .035, l, seed + 8), 0, 1)[:, None] * .85; c = c * (1 - q) + np.array([.42, .17, .06]) * g[:, None] * q
        for a, b, z0, z1 in pale:
            i = box01(P[:, 0], a, b, .03) * box01(P[:, 2], z0, z1, .03); o = box01(P[:, 0], a - .05, b + .05, .08) * box01(P[:, 2], z0 - .05, z1 + .06, .08) - i; c = c * (1 + .42 * i - .30 * np.clip(o, 0, 1))[:, None]
        return np.clip(c, .01, 1)
    return f
def clutter_card(m, kind, i, x, z, w, y, rz=0., tape=True, rg=None):
    """paper stuck to the inside of a pane, picture to the street. y = glass"""
    h = w * asp(kind, i); a = math.radians(rz); X = np.array([math.cos(a), 0, math.sin(a)]); Z = np.array([-math.sin(a), 0, math.cos(a)]); c = np.array([x, y + .0035, z]); p = [c - X * w / 2 - Z * h / 2, c + X * w / 2 - Z * h / 2, c + X * w / 2 + Z * h / 2, c - X * w / 2 + Z * h / 2]; p[1] = p[1] + [0, .012, 0]; printq(m, kind, i, *p, col=(.80, .76, .66)); s_, u0, v0, u1, v1 = PR[kind][int(i) % len(PR[kind])]; m.add(np.array([p[1], p[0], p[3], p[2]]) + [0, .003, 0], [(0, 1, 2, 3)], "print" + "AB"[s_], uv=[(u1, v0), (u0, v0), (u0, v1), (u1, v1)], col=(.50, .47, .40))
    if tape:
        for q in p[2:] + ([p[0]] if (rg is None or rg.random() < .6) else []): m.push(Tm(*(q - [0, .0015, 0]), ry=RG(int(abs(q[0]) * 1e4)).uniform(20, 70))); m.quad((-.021, 0, -.008), (.021, 0, -.008), (.021, 0, .008), (-.021, 0, .008), "paper", (.44, .36, .20)); m.pop()
# ---------- wooden shopfront of 1901
def bay(m, l, S, rg, panes=3, tq=3, first=True, last=True, tfill=(), boards=()):
    """run of shop window in a segment frame: panelled base, sill, plate glass between slim bars, transom lights. tfill {index: what}"""
    mt = S["mt"]; zr, za, zb, zc = S["riser"], S["riser"] + .07, S["head"], S["top"]; y = -.03
    bd(m, 0, l, y - .030, .06, -.35, .115, mt, rg, .55, .75, b=.006, j=.002)                                          # base board, wet and kicked
    n = max(1, round(l / .92)); bd(m, 0, l, y + .012, .06, .11, zr, mt, rg, .16, .4); st = .085
    for i in range(n + 1): x = l * i / n; bd(m, max(0, x - st / 2 - (0 if 0 < i < n else st / 2)), min(l, x + st / 2 + (0 if 0 < i < n else st / 2)), y - .008, .02, .112, zr, mt, rg, .22, .4, j=.0008)
    for z0, z1 in ((.115, .19), (zr - .07, zr)): bd(m, 0, l, y - .0040, .02, z0, z1, mt, rg, .25, .45, j=.0006)
    for i in range(n):
        a, b = l * i / n + st / 2 + (0 if i else st / 2), l * (i + 1) / n - st / 2 - (0 if i < n - 1 else st / 2); p = [(0, 0), (.006, .004), (.014, .004), (.020, -.010)]; strip(m, [(q[1] * -1 + .0, q[0]) for q in p] if False else [(0, 0), (.010, .004), (.007, .014), (-.004, .020)], [(a, y - .003, .19), (b, y - .003, .19), (b, y - .003, zr - .07), (a, y - .003, zr - .07)], mt, rg, .22, .5, closed=True, up=(0, -1, 0)) if False else None
        for s, (q0, q1) in enumerate((((a, .19), (b, .19)), ((b, .19), (b, zr - .07)), ((b, zr - .07), (a, zr - .07)), ((a, zr - .07), (a, .19)))):                                      # quarter round moulding inside the frame
            q0, q1 = np.array(q0), np.array(q1); d = (q1 - q0) / np.linalg.norm(q1 - q0); nn = np.array([-d[1], d[0]]); e0, e1 = q0, q1; w_ = .016; pr = [(0, -.008), (.004, -.013), (.010, -.011), (w_, .010)]; V = [(e0 + nn * u + d * u, v) for u, v in pr] + [(e1 + nn * u - d * u, v) for u, v in pr]; m.add([(p_[0], y + v, p_[1]) for p_, v in V], [(j, j + 4, j + 5, j + 1) for j in range(3)], mt, uv=[(k_ * .008, (0 if t_ == 0 else np.linalg.norm(q1 - q0))) for t_ in (0, 1) for k_ in range(4)], col=(.2, .55, rg.random()), sm=True)
        bd(m, a + .055, b - .055, y + .000, y + .02, .19 + .055, zr - .07 - .055, mt, rg, .14, .35, b=.010)
    m.push(Tm(0, 0, 0)); pk = S.get("coat"); V = [(-.092, zr), (-.092, zr + .022), (-.02, zr + .055), (.10, zr + .062), (.10, zr)] if not pk else [(-.0905, zr + .0005), (-.0905, zr + .0208), (-.02, zr + .0532), (.10, zr + .060), (.10, zr + .0005)]; slab(m, V, -.004, l + .004, mt, (.62, .5, rg.random())); m.pop()                       # sloping sill
    if pk:                          # bare wood and flakes instead of a picture of them
        w_, sd = S.get("bare", .42), int(l * 1000) + int(zr * 100); e_ = np.array([0, .072, .033]); h_ = np.linalg.norm(e_); flakes.peel(m, (0, -.092, zr), (1, 0, 0), (0, 0, 1), l, .022, lambda u, v: w_ * .75 + .45 * flakes.ss(v, .009, .022), sd, pk); flakes.peel(m, (0, -.092, zr + .022), (1, 0, 0), e_ / h_, l, h_, lambda u, v: w_ + .30 * np.exp(-v / .011) - .22 * flakes.ss(v, .05, .078), sd + 1, pk)
    strip(m, [(0, 0), (.014, -.004), (.018, -.020), (0, -.026)], [(0, -.055, zr), (l, -.055, zr)], mt, rg, .3, .6); m.box(-.02, l + .02, .046, .10, zc - .014, zc + .10, "lead", (.03, .03, .025), b=0)          # nothing shines through above the transom
    f = .042; bd(m, 0, f, -.022, .05, za, zb, mt, rg, .16, .2, b=.007); bd(m, l - f, l, -.022, .05, za, zb, mt, rg, .16, .2, b=.007); bd(m, f, l - f, -.018, .05, za - .012, za + .034, mt, rg, .50, .5, b=.007); bd(m, f, l - f, -.018, .05, zb - .04, zb, mt, rg, .14, .35, b=.007)
    for i in range(1, panes): x = l * i / panes; bd(m, x - .017, x + .017, -.020, .045, za + .03, zb - .035, mt, rg, .24, .25, b=.008)
    for i in range(panes): pane(m, l * i / panes + .02, l * (i + 1) / panes - .02, za + .02, zb - .02, .012 + rg.normal(0, .0015), "glass", old=.0, n=(8, 6), seed=int(rg.integers(9999)), tilt=.003)
    bd(m, 0, l, -.055, .07, zb, zb + .095, mt, rg, .14, .3, b=.008, j=.001); strip(m, [(0, 0), (.022, .004), (.026, .014), (.012, .026), (0, .028)], [(0, -.055, zb + .05), (l, -.055, zb + .05)], mt, rg, .16, .5)
    z0, z1 = zb + .095, zc; bd(m, 0, .04, -.016, .045, z0, z1, mt, rg); bd(m, l - .04, l, -.016, .045, z0, z1, mt, rg); bd(m, .04, l - .04, -.015, .045, z1 - .04, z1, mt, rg, .12, .5); bd(m, .04, l - .04, -.015, .045, z0, z0 + .028, mt, rg, .3, .5)
    for i in range(1, tq): x = l * i / tq; bd(m, x - .011, x + .011, -.012, .04, z0 + .028, z1 - .04, mt, rg, .2, .3, b=.004)
    for i in range(tq):
        a, b = l * i / tq + .011 + (.029 if i == 0 else 0), l * (i + 1) / tq - .011 - (.029 if i == tq - 1 else 0); k = tfill.get(i, "glass") if isinstance(tfill, dict) else "glass"; lo, hi = z0 + .028, z1 - .04
        if k == "ply": m.box(a, b, .0, .012, lo, hi, "ply2", (.55, .52, .47), b=.001); [m.lathe([(.005, 0), (.004, .002), (.001, .0025)], "lead", (.3, .22, .16), n=8, at=(0, 0, 0)) for _ in ()]
        elif k == "painted": m.quad((a, .012, lo), (b, .012, lo), (b, .012, hi), (a, .012, hi), mt, (.16, .45, rg.random()))
        elif k == "vent":
            m.box(a, b, .0, .012, lo, hi, "alu", (.40, .40, .38), b=.001); c, zc_ = (a + b) / 2, (lo + hi) / 2; m.push(Tm(c, .0, zc_, rx=90)); m.lathe([(.18, 0), (.18, .03), (.165, .035), (.155, .0)], "alu", (.36, .36, .34), n=32, cap=False); m.pop(); [m.box(c - .15, c + .15, -.028 + .008 * (j % 2), -.018, zc_ - .14 + j * .035, zc_ - .115 + j * .035, "alu", (.30, .30, .28), b=.001) for j in range(9)]
        elif k == "prism":                                                                                                         # luxfer prism tiles
            pane(m, a, b, lo, hi, .016, "glassp", n=(2, 2), seed=i); nx, nz = max(2, round((b - a) / .102)), max(2, round((hi - lo) / .102)); [m.box(a + (b - a) * j / nx - .0025, a + (b - a) * j / nx + .0025, .006, .0142, lo, hi, "lead", (.10, .10, .09), b=0) for j in range(1, nx)]; [m.box(a, b, .006, .0142, lo + (hi - lo) * j / nz - .0025, lo + (hi - lo) * j / nz + .0025, "lead", (.10, .10, .09), b=0) for j in range(1, nz)]
        else: pane(m, a, b, lo, hi, .012, "glassd", old=1., n=(4, 4), seed=i * 7 + int(l * 100), tilt=.002)
        putty(m, a, b, lo, hi, .012 if k != "prism" else .008, mt, rg, .008) if k in ("glass", "prism") else None
def doorleaf(m, w, h, mt, rg, brass=(.42, .30, .13), coat=None):
    """old glazed shop door. origin at the hinge foot, front to -y, leaf 45 mm"""
    s = .108; y0, y1 = 0, .045; bd(m, 0, s, y0, y1, 0, h, mt, rg, .22, .3); bd(m, w - s, w, y0 + (.0014 if coat else 0), y1, 0, h, mt, rg, .55, .45); bd(m, s, w - s, y0 + .001, y1 - .001, 0, .23, mt, rg, .6, .6); bd(m, s, w - s, y0 + .001, y1 - .001, h - .115, h, mt, rg, .16, .3); bd(m, s, w - s, y0 + .001, y1 - .001, .72, .85, mt, rg, .42, .4); bd(m, s, w - s, y0 + .014, y1 - .014, .23, .72, mt, rg, .3, .4); bd(m, s + .05, w - s - .05, y0 + .006, y1 - .006, .28, .67, mt, rg, .25, .35, b=.010)
    if coat:                        # the lock side: worn bare round the handle, wet at the foot; nothing under the brass plates
        def we(u, v): z = u + .205; pt = (np.abs(v - s / 2) < .027) & (z > .92) & (z < 1.17); return np.where(pt, 1., .10 + .62 * np.exp(-((z - 1.09) / .19) ** 2 - ((v - .035) / .055) ** 2) + .40 * np.exp(-(z - .205) / .11))
        flakes.peel(m, (w, y0, .205), (0, 0, 1), (-1, 0, 0), h - .209, s, we, 771, coat, lift=.6)
    pane(m, s, w - s, .85, h - .115, .022, "glassh", old=.35, n=(5, 7), seed=5, flip=False); putty(m, s, w - s, .85, h - .115, .022, mt, rg, .012)
    m.box(.02, w - .02, -.002, .001, .02, .20, "brass", np.array(brass) * .8, b=.0005); hx = w - s / 2; m.box(hx - .022, hx + .022, -.004, 0, .93, 1.16, "brass", brass, b=.0015); m.tube(spl([(hx, -.004, 1.13), (hx, -.045, 1.12), (hx, -.052, 1.04), (hx, -.045, .96), (hx, -.004, .95)], 5), .008, "brass", np.array(brass) * 1.3, n=10); m.box(hx - .012, hx + .012, -.02, -.004, 1.17, 1.18, "brass", brass, b=.002); m.push(Tm(hx, -.001, 1.30, rx=90)); m.lathe([(.016, 0), (.015, .006), (.004, .008)], "brass", brass, n=16); m.pop()
    m.box(w * .5 - .13, w * .5 + .13, -.004, 0, .765, .81, "brass", np.array(brass) * .9, b=.001); m.box(w * .5 - .10, w * .5 + .10, -.007, -.003, .772, .802, "brass", np.array(brass) * .6, b=.001)       # letter flap
    m.box(s, w - s, .046, .07, 1.0, 1.03, mt, (.5, .4, .5), b=.004)
def corners(m, P, layers):
    """joinery that closes the outer corners between two runs of shop window: a mitred piece for every layer (z0, z1, how far it stands out, material, colour[, how far out at the top])"""
    for q, r in zip(P, P[1:]):
        if q[0] != "glass" or r[0] != "glass": continue
        C = np.array([r[1], r[2]], float); e1, e2 = (np.array([k[3] - k[1], k[4] - k[2]]) / math.hypot(k[3] - k[1], k[4] - k[2]) for k in (q, r))
        if e1[0] * e2[1] - e1[1] * e2[0] < .05: continue
        n1, n2 = np.array([e1[1], -e1[0]]), np.array([e2[1], -e2[0]]); mi = (n1 + n2) / (1 + n1 @ n2); ring = lambda d: [C - (e1 - e2) * 0 - mi * .02, C + n1 * d - e1 * .003, C + mi * d, C + n2 * d + e2 * .003]
        for z0, z1, d, mt, col, *up in layers:
            a, b = ring(d), ring(up[0] if up else d); A, B_ = [(*v, z0) for v in a], [(*v, z1) for v in b]; ar = sum(a[i][0] * a[(i + 1) % 4][1] - a[(i + 1) % 4][0] * a[i][1] for i in range(4))
            if ar < 0: A, B_ = A[::-1], B_[::-1]
            m.poly(B_, mt, col); m.poly(A[::-1], mt, col); V = np.array(A + B_); m.add(V, [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], mt, col=col)
def woodcorner(m, P, S, rg):
    k, zr, zb, zc = S["mt"], S["riser"], S["head"], S["top"]; c = lambda w, d: (w, d, rg.random())
    corners(m, P, [(-.35, .113, .0605, k, c(.55, .75)), (.113, zr - .025, .0385, k, c(.24, .4)), (zr - .025, zr, .072, k, c(.3, .6)), (zr, zr + .022, .0925, k, c(.62, .5)), (zr + .022, zr + .055, .0925, k, c(.62, .5), .021), (zr + .055, zb, .0225, k, c(.20, .25)), (zb, zb + .095, .0555, k, c(.14, .3)), (zb + .095, zc, .0165, k, c(.14, .3))])
def soffit(m, P, d0, d1, vd, z, col):
    """ceiling of the recess, cut along the slanted side windows"""
    i = next(k for k, q in enumerate(P) if q[0] == "door"); L0, R0 = P[i - 1][1], P[i + 1][3]; m.quad((d0 - .02, vd + .05, z), (d1 + .02, vd + .05, z), (R0 + .03, .12, z), (L0 - .03, .12, z), "plaster", col, n=(6, 4)); m.quad((L0 - .06, .12, z), (R0 + .06, .12, z), (R0 + .06, .02, z), (L0 - .06, .02, z), "plaster", col, n=(6, 1))
def porch(m, P, d0, d1, vd, mt, col, seed=0, z0=.010, z1=.020):
    """floor of the recess as one solid slab from the kerb stone to the door, over its whole width; grey where people walk, dark in the corners"""
    i = next(k for k, q in enumerate(P) if q[0] == "door"); L0, R0 = P[i - 1][1], P[i + 1][3]; n, k = 40, 24; s, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k)); s, t = s.ravel(), t.ravel(); y = .05 + (vd + .03 - .05) * t; a = L0 - .03 + (d0 - .04 - L0 + .03) * t; b = R0 + .03 + (d1 + .04 - R0 - .03) * t; V = np.c_[a + (b - a) * s, y, z0 + (z1 - z0) * t]
    ed = np.minimum(np.minimum(s, 1 - s) * (b - a), (1 - t) * (vd - .02)); g = 1 - .62 * np.exp(-ed / .07) * (.5 + .9 * fb(V, 5., seed)) - .34 * np.clip(fb(V, 2.3, seed + 1) * 1.8 - .6, 0, 1) + .10 * np.exp(-((V[:, 0] - (d0 + d1) / 2) / .38) ** 2); C = np.array(col) * np.clip(g, .16, 1.2)[:, None]; m.add(V, gridf(n, k), mt, col=np.clip(C, 0, 1)); q = [V[0], V[n - 1], V[-1], V[-n]]
    for u, v in zip(q, q[1:] + q[:1]): m.quad((u[0], u[1], -.25), (v[0], v[1], -.25), tuple(v), tuple(u), mt, np.array(col) * .5)
    return L0, R0
exec(open(os.path.dirname(os.path.abspath(__file__)) + "/furn.py", encoding="utf-8").read())
exec(open(os.path.dirname(os.path.abspath(__file__)) + "/goods.py", encoding="utf-8").read())
exec(open(os.path.dirname(os.path.abspath(__file__)) + "/bicycle.py", encoding="utf-8").read())
exec(open(os.path.dirname(os.path.abspath(__file__)) + "/fronts3.py", encoding="utf-8").read())
