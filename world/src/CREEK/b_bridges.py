"""stone bridge at the edge of town and the old wooden footbridge in the woods"""
import numpy as np, math, ck, uemat, cground as g, plan, stones as st
from plan import noise
def frame(b): c, s = math.cos(b["heading"]), math.sin(b["heading"]); return np.array([[c, -s, 0, b["c"][0]], [s, c, 0, b["c"][1]], [0, 0, 1, 0], [0, 0, 0, 1.]])       # x along the path, y left, z = film z
def stone():
    b = plan.BRIDGES[0]; M = frame(b); z0 = b["z"]; W = 3.05; T = .40; hw = W / 2 + T / 2; Lp = 5.4; gx = np.linspace(-7, 7, 141); gh = plan.z(M[0, 0] * gx + M[0, 3], M[1, 0] * gx + M[1, 3]); dz = lambda x: z0 + .30 * np.clip(1 - (np.asarray(x) / 5.3) ** 2, 0, 1); a, zs = 2.5, b["water"] + .22; zc = z0 + .30 - .50; r = zc - zs; Rad = (a * a + r * r) / (2 * r); zC = zc - Rad; th = .36
    rock = ck.prop("CREEK_stone_bridge", "mossy_rock", size=1.5, tint=(.86, .80, .70), moss=.42, desat=.45, bump=1.1); mort = ck.prop("CREEK_stone_mortar", "rock_ground_02", size=1.1, tint=(.72, .68, .60), moss=.4, desat=.5)
    hole = lambda z: math.sqrt(max((Rad + th * .98) ** 2 - (z - zC) ** 2, 0)) if z > zC else 0.
    top = lambda x: float(dz(x)) + .74 - .16 * max(0, (abs(x) - 4.7) / .7); bot = lambda x: float(np.interp(x, gx, gh)) - .45; P = []
    for i, y in enumerate((-hw, hw)): S, O, R_ = st.wall(-Lp, Lp, top, bot, hole, depth=T, seed=3 + i, v0=-3.3); Q = M.copy(); Q[:3, 3] = (M @ [0, y, 0, 1])[:3]; P.append(st.place(S * [1.02, 1.04, 1.04], O, R_, Q, seed=20 + i, k=8, rough=.022, tint=.13))
    cap = st.add(*P); P = []
    rng = np.random.default_rng(8)                     # cap stones, one has slid
    for i, y in enumerate((-hw, hw)):
        x = -Lp - .06
        while x < Lp: l = rng.uniform(.5, .86); l = Lp + .06 - x if x + l > Lp - .25 else l; cx = x + l / 2; tz = top(cx) + .055; sl = i == 1 and 1.2 < cx < 1.9; X = np.array([math.cos(q := math.atan((top(cx + .1) - top(cx - .1)) / .2 + (.05 if sl else 0))), .09 if sl else rng.normal(0, .012), math.sin(q)]); X /= np.linalg.norm(X); Z = np.array([-X[2], rng.normal(0, .01), X[0]]); Z /= np.linalg.norm(Z); F = st.frame([cx, y + (.05 if sl else rng.normal(0, .006)), tz], X, np.cross(Z, X), Z); P.append(st.stones([(l - .014, T + .10, .135)], M[None] @ F, seed=int(1000 + x * 50 + i), n=8, k=9, rough=.02, tint=.09)); x += l
    n = 17; am = math.asin(a / Rad); S, F_ = [], []       # arch: rows of wedge stones right through the bridge
    for i in range(n):
        an = (i + .5) / n * 2 * am - am; rows = 6; yy = np.linspace(-W / 2 - T, W / 2 + T, rows + 1); yy[1:-1] += (.12 if i % 2 else -.12) + rng.normal(0, .02, rows - 1); o = np.array([math.sin(an), 0, math.cos(an)]); t = np.array([math.cos(an), 0, -math.sin(an)]); w = 2 * am / n * (Rad + th * .5)
        for y0, y1 in zip(yy, yy[1:]): p = o * (Rad + th / 2 + rng.normal(0, .008)) + [0, (y0 + y1) / 2 + (0.02 * np.sign(y0 + y1) if y0 == yy[0] or y1 == yy[-1] else 0), zC]; S.append((w - .012, y1 - y0 - .01, th * rng.uniform(.97, 1.06))); F_.append(st.frame(p, t, np.cross(o, t), o)[0])
    P.append(st.stones(S, M[None] @ np.array(F_), seed=5, k=8, rough=.02, tint=.12, n=5)); V, F, U, C = st.add(cap, *P); C = C * (.93 + .12 * noise(V[:, 0] * 1., V[:, 1] * 1. + V[:, 2], .8))[:, None]; me = ck.mesh("CREEK_stonebridge", V, F, uv=U, col=np.clip(C, 0, 1), mats=[rock]); ck.obj("CREEK_stonebridge", me, solo=1)
    # mortar core behind the stones and the filling between the walls, simple and closed: this is what you collide with
    xs = np.linspace(-Lp + .06, Lp - .06, 61); V, F = [], []
    lo = np.array([max(bot(x) + .1, zC + math.sqrt(max((Rad + .05) ** 2 - x * x, 0)) if abs(x) < a + .02 else -99) for x in xs]); hi = np.array([top(x) - .05 for x in xs])
    for y in (-hw, hw):
        for s in (-1, 1):
            k = len(V); V += [(x, y + s * (T / 2 - .075), l) for x, l in zip(xs, lo)] + [(x, y + s * (T / 2 - .075), h) for x, h in zip(xs, hi)]; i = np.arange(60) + k; q = np.stack([i, i + 1, i + 62, i + 61], 1); F.append(q if s < 0 else q[:, ::-1])
        k = len(V) - 244; i = np.arange(60) + k; F.append(np.stack([i + 61, i + 62, i + 184, i + 183], 1)); F.append(np.array([[k, k + 61, k + 183, k + 122], [k + 60, k + 182, k + 243, k + 121]]))
    V = np.array(V); nv = V @ M[:3, :3].T + M[:3, 3]; me = ck.mesh("CREEK_stonebridge_core", nv, F, uv=np.stack([V[:, 0], V[:, 2]], 1), mats=[mort], smooth=False, col=np.full((len(V), 3), .7)); ck.obj("CREEK_stonebridge_core", me, solo=1)
    # abutments below the arch and the road over it
    ny, nx = 17, 107; X, Y = np.meshgrid(np.linspace(-5.3, 5.3, nx), np.linspace(-W / 2 - .05, W / 2 + .05, ny), indexing="ij"); wx, wy = M[0, 0] * X + M[0, 1] * Y + M[0, 3], M[1, 0] * X + M[1, 1] * Y + M[1, 3]; e = np.clip((np.abs(X) - 4.5) / .8, 0, 1); Z = dz(X) + .02 - .10 * e ** 2 + .05 * np.clip(np.abs(Y) / 1.5 - .55, 0, 1) - .03 * np.exp(-((np.abs(Y) - .1) / .5) ** 2) + .012 * noise(wx, wy, .5); k = (np.arange(nx - 1)[:, None] * ny + np.arange(ny - 1)[None]).ravel(); F = np.stack([k, k + ny, k + ny + 1, k + 1], 1); ed = np.abs(Y) / 1.5; n1 = noise(wx, wy, .7); m = np.clip((ed - .62) * 4 + n1 * .9, 0, 1); p = np.clip(1.15 - ed * .6 + n1 * .2, 0, 1) * (1 - m); gr = np.clip(.45 + .7 * n1, 0, .7) * (1 - m)
    me = ck.mesh("CREEK_stonebridge_road", np.stack([wx, wy, Z], -1).reshape(-1, 3), F, uv=np.stack([m, 0 * m], -1).reshape(-1, 2), col=np.stack([p, 0 * p, gr], -1).reshape(-1, 3), mats=[ck.own(uemat.tile("CREEK_gravel_road", "forest_leaves_03", size=1.7), "M_CreekGround")]); ck.obj("CREEK_stonebridge_road", me, solo=1)
def wood():
    b = plan.BRIDGES[1]; M = frame(b); L = b["span"] / 2 + .25; hx = np.array([-L, L]); hz = plan.z(M[0, 0] * hx + M[0, 3], M[1, 0] * hx + M[1, 3]); rng = np.random.default_rng(4); dk = lambda x: np.interp(x, hx, hz + .035) + .10 * (1 - (np.asarray(x) / L) ** 2)     # slight camber
    grey = ck.prop("CREEK_wood_boards", "rough_wood", size=1.1, tint=(.78, .74, .66), moss=.16, wet=.5, desat=.35); beam = ck.prop("CREEK_wood_beams", "weathered_planks", size=1.3, tint=(.62, .55, .45), moss=.75, desat=.3); rail = ck.prop("CREEK_wood_rail", "rough_wood", size=.9, tint=(.95, .82, .62), moss=.04, desat=.1, rough_mul=.72); logm = ck.prop("CREEK_bark_beam", "bark_willow", size=1.0, tint=(.95, .9, .8), moss=.9); iron = ck.prop("CREEK_metal_rust", "rusty_metal_04", size=.6, moss=0) if __import__("os").path.isdir(ck.R + "/assets/ph/rusty_metal_04") else beam
    B, C = [], []; x = -L + .02; i = 0; th = .042
    while x < L - .05:
        w = rng.choice([.142, .142, .165, .12]); cx = x + w / 2; sl = 1.18 + rng.normal(0, .025); miss = i == 33; loose = i in (12, 13, 40); q = ck.box((w - .004, sl, th), .004, seed=i, warp=.006, cuts=3); a = math.atan((dk(cx + .1) - dk(cx - .1)) / .2)
        if not miss: Q = np.array(ck.T(cx, rng.normal(0, .015), dk(cx) - th / 2 + (.012 if loose else rng.normal(0, .002)), rng.normal(0, .006) + (.05 if loose else 0), 1, (.02 if loose else rng.normal(0, .004), -a + rng.normal(0, .008)))); V, F, U = ck.moved(q, M @ Q); r = q[0]; wear = np.exp(-((np.abs(r[:, 1]) - .12) / .22) ** 2) * (r[:, 2] > 0); k = rng.uniform(.72, 1.06) * (.80 + .28 * wear - .22 * (np.abs(r[:, 1]) > sl * .42)); C.append(np.clip(np.stack([k, k * .985, k * .95], 1), 0, 1)); B.append((V, F, U))
        x += w + rng.uniform(.006, .016); i += 1
    V, F, U = ck.join(B); ck.obj("CREEK_footbridge_deck", ck.mesh("CREEK_footbridge_deck", V, F, uv=U, col=np.concatenate(C), mats=[grey], smooth=False), solo=1, ue_col=0); q = np.linspace(-L, L, 33); ck.slab("CREEK_footbridge_walk", M, q, dk(q) - .003, 1.22, grey)
    P = []
    for y in (-.42, .42): t = np.linspace(-L - .45, L + .45, 24); r = .135 + .012 * np.sin(t * 1.7 + y * 9); P.append(ck.moved(ck.tube(np.stack([t, y + .02 * np.sin(t * .9 + y), dk(np.clip(t, -L, L)) - th - r + .01], 1), r, 14), M))
    V, F, U = ck.join(P); ck.obj("CREEK_footbridge_logs", ck.mesh("CREEK_footbridge_logs", V, F, uv=U, mats=[logm]), solo=1); P, H, N = [], [], []
    px = [-L + .22, -L / 3 - .05, L / 3 + .05, L - .22]
    for sd in (-1, 1):
        tops = []
        for j, x in enumerate(px): lean = rng.normal(0, .018) + (.05 * sd if (j, sd) == (2, 1) else 0); h = 1.42; Q = np.array(ck.T(x, sd * .625, dk(x) - .32 + h / 2, 0, 1, (-lean, rng.normal(0, .012)))); P.append(ck.moved(ck.box((.088, .088, h), .007, seed=60 + j + (sd > 0) * 9, warp=.004, cuts=3), M @ Q)); tops.append((Q @ [0, -.0, h / 2 - .02, 1])[:3])
        for j in range(3):                      # rails: a round-worn hand rail and a thinner middle rail
            a, c = tops[j] + [0, 0, .012], tops[j + 1] + [0, 0, .012]
            for k, (dz, r, L_) in enumerate(((0, .036, H), (-.46, .026, H))): u = np.linspace(-.06 if j == 0 else 0, 1.06 if j == 2 else 1, 10)[:, None]; q = a + (c - a) * u + [0, -sd * (.0 if k == 0 else .055), dz]; q[:, 2] -= .012 * np.sin(np.pi * u[:, 0]) * (1 + k); L_.append(ck.moved(ck.tube(q, r * (1 + .05 * np.sin(np.arange(10) * 1.9 + j)), 12), M))
        for j, x in enumerate(px): Q = np.array(ck.T(x, sd * .672, dk(x) - .13, 0, 1, (0, math.pi / 2 * 0))); N.append(ck.moved(ck.tube(np.array([[0, -.006, 0], [0, .012, 0]]), .013, 8), M @ Q)); N.append(ck.moved(ck.tube(np.array([[0, -.006, -.1], [0, .012, -.1]]), .013, 8), M @ Q))
    for x in np.linspace(-L + .5, L - .5, 6): P.append(ck.moved(ck.box((.10, 1.36, .11), .006, seed=int(x * 9) + 90, warp=.004, cuts=2), M @ np.array(ck.T(x, 0, dk(x) - th - .30))))
    for nm, Q, mt in (("posts", P, beam), ("handrail", H, rail), ("bolts", N, iron)): V, F, U = ck.join(Q); c = np.clip(.86 + .2 * noise(V[:, 0] + V[:, 2], V[:, 1] - V[:, 2], .35), 0, 1); ck.obj("CREEK_footbridge_" + nm, ck.mesh("CREEK_footbridge_" + nm, V, F, uv=U, col=np.stack([c, c, c * .97], 1), mats=[mt], smooth=nm != "posts"), solo=1)
    # flat stones that carry the ends
    S, O = [], []
    for x in (-L - .12, L + .12):
        for y in (-.62, -.2, .25, .66): S.append((.42 + rng.uniform(-.05, .1), .46, .26)); wx, wy = (M @ [x + .1 * np.sign(x), y, 0, 1])[:2]; O.append(np.array(ck.T(wx, wy, float(plan.z(wx, wy)) - .13 + .02, b["heading"] + rng.normal(0, .12), 1, (rng.normal(0, .03), rng.normal(0, .03)))))
    V, F, U, C = st.stones(S, O, seed=77, n=8, k=5, rough=.05); ck.obj("CREEK_stone_sill", ck.mesh("CREEK_stone_sill", V, F, uv=U, col=np.clip(C, 0, 1), mats=[ck.prop("CREEK_stone_sill", "mossy_rock", size=1.3, tint=(.8, .76, .68), moss=.5, desat=.4)]), solo=1)
def build(): stone(); wood(); print("BY bridges ok", flush=True)
