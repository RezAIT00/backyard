"""dead wood: fallen trunks, stumps, driftwood caught at stones, roots in the banks and across the path, undercut banks with hanging roots"""
import numpy as np, math, ck, cground as g, plan, uemat, b_water, b_rocks
from plan import noise
G1 = lambda x, y: float(g.gz(np.array([x]), np.array([y]))[0])
def kit(id, names, key, **o):
    out = []
    for i, n in enumerate(names):
        for me in ck.model(f"{key}{i}", id, name="CREEK_" + key, only=n, **o):
            if out: me.materials[0] = out[0][0].materials[0]
            me.name = f"CREEK_{key}{i}"; c = ck.co(me); out.append((me, c.min(0), c.max(0)))
    return out
class Lie:
    n = 0
    def __call__(s, k, x, y, yaw, length=None, sink=.25, roll=0., dz=0., name="wood", col=None, ground=True, pitch=0.):
        """lays a long thing on the ground: its long axis along yaw, both ends on the skin, sink = part of its thickness under ground"""
        me, a, b = k; d = b - a; ax = 0 if d[0] >= d[1] else 1; f = (length / d[ax]) if length else 1.; l = d[ax] * f; th = d[2] * f; ca, sa = math.cos(yaw), math.sin(yaw); h0, h1 = G1(x - ca * l * .36, y - sa * l * .36), G1(x + ca * l * .36, y + sa * l * .36); p = math.atan2(h1 - h0, .72 * l) + pitch if ground else pitch; z = ((h0 + h1) / 2 if ground else 0) - sink * th + dz
        M = ck.Matrix.Translation((x, y, z)) @ ck.Matrix.Rotation(yaw, 4, "Z") @ ck.Matrix.Rotation(-p, 4, "Y") @ ck.Matrix.Rotation(roll, 4, "X") @ ck.Matrix.Rotation(-math.pi / 2 if ax else 0, 4, "Z") @ ck.Matrix.Scale(f, 4); Lie.n += 1; return ck.obj(f"CREEK_{name}_{Lie.n:03d}", me, M, **({} if col is None else dict(ue_col=col)))
def undercut(places, r):
    """grass and soil that hangs over the water on the outside of a bend, with thin roots under it"""
    m = ck.own(uemat.tile("CREEK_leaves_bank", "forest_leaves_03", size=1.7), "M_CreekGround"); rm = ck.prop("CREEK_root_thin", "bark_brown_02", size=.35, tint=(.75, .62, .5), moss=.15, desat=.2); n = 0; VV, FF, UU, CC = [], [], [], []; RT = []; k0 = 0
    for s0, sd, L in places:
        S = np.arange(-L / 2, L / 2 + .01, .12); m_ = len(S); en = np.sqrt(np.clip(1 - (S / (L / 2)) ** 2, 0, 1)); wl = b_water.surface(s0 + S); U = np.linspace(0, 4.5, 120); X, Y, _ = g.creek_at((s0 + S)[:, None] * np.ones((1, 120)), sd * U[None]); H = g.gz(X.ravel(), Y.ravel()).reshape(m_, -1) - wl[:, None]; at = lambda h: np.array([U[np.argmax(q > h)] for q in H]); u1, u2, u0 = at(.62), at(.44), at(.20); w = .5 + .5 * np.sin(S * 3.1 + s0) * .5 + .15 * np.sin(S * 8 + s0); out = np.maximum(u2 - (.14 + .30 * w) * en, u0 - .55); th = .13 + .05 * np.sin(S * 5 + s0)
        prof = [(u1 + .5, None, .0), (u1 + .12, None, .025), (u1 * .5 + u2 * .5, None, .05), (u2 * .6 + out * .4, .47, 0), (out + .06, .445, 0), (out, .40, 0), (out + .02, .40 - th * .55, 0), (out + .10, .40 - th, 0), (u2 * .5 + out * .5 + .05, .36 - th, 0), (u2 + .12, .30 - th, 0)]; P = []
        for j, (u, h, dz) in enumerate(prof):
            u = u + .02 * np.sin(S * 11 + j * 2.1); x, y, _ = g.creek_at(s0 + S, sd * u); gg = g.gz(x, y); z = gg + dz * en - .02 * (1 - en) if h is None else np.where(en > .12, wl + (h - .05) * 1 + .0 + .05 * en + .02 * np.sin(S * 7 + j), gg - .03); z = z if h is None else np.minimum(z, gg + .9); P.append(np.stack([x, y, z], 1))
        P = np.stack(P, 1); q = P.shape[1]; i = (np.arange(m_ - 1)[:, None] * q + np.arange(q - 1)[None]).ravel() + k0; F = np.stack([i, i + q, i + q + 1, i + 1], 1); F = F if sd > 0 else F[:, ::-1]; V = P.reshape(-1, 3); a, b = V[F[:, 1] - k0] - V[F[:, 0] - k0], V[F[:, 3] - k0] - V[F[:, 0] - k0]; up = np.cross(a, b)[:q - 1, 2].mean(); F = F if np.cross(a, b).reshape(m_ - 1, q - 1, 3)[:, :3, 2].mean() > 0 else F[:, ::-1]; VV.append(V); FF.append(F); k0 += len(V); mo = .55 + .4 * noise(V[:, 0], V[:, 1], .9); mud = np.tile(np.array([0, 0, 0, .1, .25, .7, 1, 1, 1, 1]), m_); UU.append(np.stack([np.clip(mo, 0, 1) * (mud < .5), np.ones(len(V))], 1)); CC.append(np.stack([0 * mud, mud, 0 * mud], 1)); n += 1
        for c in range(int(L * 7)):
            i = r.integers(1, m_ - 1); p = P[i, 7] * (1 - (t := r.random())) + P[i, 9] * t; l = r.uniform(.12, .42) * en[i]; dirv = np.array([r.normal(0, .5), r.normal(0, .5), -1.]); K = 8; q_ = np.linspace(0, 1, K); w1, w2 = r.normal(0, .06, 2); path = p + [0, 0, .03] + dirv * (q_ * l)[:, None] * [q_[:, None][0, 0] + .7, .7, 1] + np.stack([w1 * np.sin(q_ * 5), w2 * np.sin(q_ * 4 + 1), 0 * q_], 1); R0 = r.uniform(.002, .009); v, f, u = ck.tube(path, R0 * (1 - .75 * q_), n=5, cap=False); RT.append((v, f, u))
    if n: me = ck.mesh("CREEK_undercut", np.concatenate(VV), np.concatenate(FF), uv=np.concatenate(UU), col=np.concatenate(CC), mats=[m]); ck.obj("CREEK_undercut", me, solo=1, ue_col=1); V, F, U = ck.join(RT); ck.obj("CREEK_hangroots", ck.mesh("CREEK_hangroots", V, F, uv=U, mats=[rm]), solo=1, ue_col=0)
    print("BY undercut", n, flush=True)
def bends():
    """best places for undercut banks: steep on one side"""
    out = []; S = np.arange(20, g.CCS[-1] - 20, .5)
    for sd in (-1, 1):
        for s in S:
            hw = float(plan.creek_hw(s)); u = np.linspace(0, hw + 2, 40); x, y, _ = g.creek_at(np.full(40, s), sd * u); h = plan.z(x, y) - float(plan._water_s(s)); a, b = u[np.argmax(h > .05)], u[np.argmax(h > .6)]
            if h.max() > .65 and b > a: out.append((b - a, s, sd))
    out.sort(); pick = []
    for w, s, sd in out:
        if w > .95 or len(pick) >= 16: break
        if all(abs(s - p[0]) > 14 for p in pick) and all(abs(s - f) > 2 for f, _ in plan.FALLS) and all(math.hypot(float(g.creek_at(s, 0.)[0]) - b["c"][0], float(g.creek_at(s, 0.)[1]) - b["c"][1]) > 7 for b in plan.BRIDGES): pick.append((s, sd, w))
    return pick
def build():
    r = np.random.default_rng(21); L = Lie(); cr = lambda s, u: tuple(map(float, g.creek_at(s, u))); pa = lambda s, o: tuple(map(float, g.path_at(s, o)))
    TR = kit("dead_tree_trunk", ["dead_tree_trunk"], "trunk", moss=.75, desat=.2, tint=(.85, .85, .8), tris=60000) + kit("dead_tree_trunk_02", ["dead_tree_trunk_02_LOD0"], "trunkb", moss=.7, desat=.2, tint=(.85, .85, .8)); BR = kit("dry_branches_medium_01", [f"dry_branches_medium_01_{q}" for q in "abc"], "branch", moss=.1, desat=.3, tint=(.8, .78, .74)); ST = kit("tree_stump_01", ["tree_stump_01"], "stump", moss=.6, desat=.15, tris=60000) + kit("tree_stump_02", ["tree_stump_02"], "stumpb", moss=.6, desat=.15, tris=60000)
    RC = kit("root_cluster_02", [f"root_cluster_02_{q}" for q in "abcdefgh"], "roots", moss=.35, desat=.15); SR = kit("single_root", ["single_root_LOD0"], "root1", moss=.3, desat=.15); PR = kit("pine_roots", ["pine_roots_a", "pine_roots_b"], "proots", moss=.35, desat=.15); BK = kit("bark_debris_01", [f"bark_debris_01_{q}_LOD0" for q in "abcd"], "barkbit", moss=.1, desat=.2)
    for nm, k in (("trunk", TR), ("branch", BR), ("stump", ST), ("rootc", RC), ("root1", SR), ("pine", PR), ("bark", BK)): print("BY kit", nm, [(np.round(b - a, 2).tolist(), len(me.polygons)) for me, a, b in k], flush=True)
    bits = lambda x, y, n, R: [L(BK[r.integers(len(BK))], x + r.normal(0, R), y + r.normal(0, R), r.uniform(0, 6.3), None, sink=.2, name="bark", col=0) for _ in range(n)]
    # trunks: (path s, off, yaw against the path in degrees, length, kind)
    for s, o, a, l, k in ((92, 3.0, 12, 4.4, 0), (228, -4.2, 70, 5.8, 1), (296, 3.6, -25, 4.6, 0), (384, -3.4, 35, 6.2, 1), (436, -5.0, 80, 4.2, 0), (505, -3.2, 8, 5.4, 1), (598, 3.8, -40, 5.0, 0), (642, -3.6, 20, 5.6, 1)): x, y, h = pa(s, o); L(TR[k], x, y, h + math.radians(a), l, sink=.22, roll=r.uniform(-.3, .3), name="trunk", col=1); bits(x, y, 9, 1.0)
    # one across the creek: something to balance on. One half in the water
    s = 232.; x, y, h = cr(s, 0.); hw = float(plan.creek_hw(s)); a, b = [np.array(cr(s, q)[:2]) for q in (-3.2, 3.2)]; L(TR[1], x, y, h + math.pi / 2 + .12, 7.4, sink=.18, name="trunkbridge", col=1); s = 434.; x, y, h = cr(s, .5); L(TR[0], x, y, h + .5, 4.0, sink=.45, name="trunkwet", col=1); b_water.FOAM.append((s - 1.2, .0, .45, .6))
    # stumps
    for s, o in ((74, 3.4), (118, -3.0), (176, 4.5), (238, 3.2), (331, -4.0), (372, 3.2), (424, 6.5), (466, -3.4), (528, -4.5), (612, -3.1), (655, 4.2)):
        x, y, h = pa(s, o); u = abs(float(plan.creek_uv(np.array([x]), np.array([y]))[0][0]))
        if u > 2.6 and float(plan.pond_e(np.array([x]), np.array([y]))[0]) > 1.15: L(ST[r.integers(2)], x, y, r.uniform(0, 6.3), r.uniform(.95, 1.45), sink=.16, name="stump", col=1); bits(x, y, 6, .7)
    # driftwood: on the upstream side of the falls and at the inside of bends
    for f, d in plan.FALLS:
        hw = float(plan.creek_hw(f)); sd = r.choice([-1, 1]); wl = float(b_water.surface(np.array([f - .6]))[0])
        for q in range(r.integers(3, 7)): x, y, h = cr(f - .35 + r.normal(0, .25), sd * hw * r.uniform(.45, 1.0)); L(BR[r.integers(3)], x, y, h + math.pi / 2 + r.normal(0, .5), r.uniform(.7, 1.7), sink=.3, roll=r.uniform(0, 6.3), ground=False, dz=wl + r.uniform(.0, .22), pitch=r.normal(0, .22), name="drift", col=0)
    for s in np.arange(12, g.CCS[-1] - 8, 17.):
        s += r.uniform(-6, 6); sd = r.choice([-1, 1]); hw = float(plan.creek_hw(s)); x, y, h = cr(s, sd * (hw + r.uniform(.1, .9)))
        for q in range(r.integers(1, 4)): L(BR[r.integers(3)], x + r.normal(0, .4), y + r.normal(0, .4), h + r.normal(0, .6), r.uniform(.6, 1.6), sink=.22, roll=r.uniform(-.6, .6), name="stick", col=0)
    # sticks on the woods floor
    for s in np.arange(40, g.PL - 30, 6.5):
        x, y, h = pa(s + r.uniform(-3, 3), r.choice([-1, 1]) * r.uniform(1.2, 6.0)); u = abs(float(plan.creek_uv(np.array([x]), np.array([y]))[0][0]))
        if u > 2.4 and float(plan.pond_e(np.array([x]), np.array([y]))[0]) > 1.1 and float(plan.creek_band(np.array([x]), np.array([y]))[0]) > .8: L(BR[r.integers(3)], x, y, r.uniform(0, 6.3), r.uniform(.5, 1.5), sink=.18, roll=r.uniform(-.5, .5), name="stick", col=0)
    # roots across the path, trodden flat, and out of the banks
    for s, o in ((88, .5), (132, .3), (171, -.4), (214, .4), (252, -.3), (300, .2), (345, .4), (378, -.4), (428, .3), (471, -.2), (500, .4), (532, -.4), (596, .3), (632, -.3), (668, .2)):
        x, y, h = pa(s, o); L(PR[r.integers(2)], x, y, h + math.pi / 2 + r.normal(0, .35), r.uniform(1.5, 2.3), sink=.52, name="pathroot", col=0); x, y, h = pa(s + r.uniform(.2, .6), o * 1.5); L(SR[0], x, y, h + math.pi / 2 + r.normal(0, .5), r.uniform(1.6, 2.4), sink=.45, name="pathroot", col=0)
    B = bends(); print("BY bends", [(round(s), sd, round(w, 2)) for s, sd, w in B], flush=True); undercut([(s, sd, 2.6 + 1.4 * r.random()) for s, sd, w in B], r)
    for s in np.arange(16, g.CCS[-1] - 12, 9.):
        s += r.uniform(-4, 4); sd = r.choice([-1, 1]); hw = float(plan.creek_hw(s)); wl = float(plan._water_s(s)); u = np.linspace(hw * .8, hw + 2.2, 30); x, y, h = g.creek_at(np.full(30, s), sd * u); H = g.gz(x, y) - wl; i = int(np.argmax(H > .34))
        if H[i] < .3: continue
        i0 = int(np.argmax(H > .02)); slope = math.atan2(H[i] - H[i0], max(u[i] - u[i0], .05)); k = (RC + SR)[r.integers(len(RC) + 1)]; yaw = float(h[i]) - sd * math.pi / 2 + r.normal(0, .3); L(k, float(x[i]), float(y[i]), yaw, r.uniform(1.0, 1.9), sink=.35, name="bankroot", col=0)
    print("BY wood", Lie.n, flush=True)
