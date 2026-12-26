"""settle(S, sup): last step before the grocer is saved. Every loose thing (goods, fruit) is set down on whatever lies under it: nothing hovers, nothing sinks in.
Rays go straight down from the lowest corners of a thing. Things with hang=1 (bags on a strip, bananas on a hook) stay where they are. sup = [(4 corners)] planes that stand for wires."""
import bpy, math, time, collections, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
SKIP = ("fan", "telephone", "ladder", "broom", "hand_truck", "shelf_steel", "stool", "trash_can", "bucket", "radio", "pk_shrink")
def co_(me): a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); return a.reshape(-1, 3).astype(float)
def loose(ob): n = ob.data.name; return ob.get("hang") is None and (n.startswith("pk_") or n.endswith("_t") or n.endswith("_t_brown")) and not any(q in n for q in SKIP)
def settle(S, sup=(), reach=.10, CELL=.15):
    t0 = time.time(); obs = [o for o in S.col.objects if o.type == "MESH" and not o.get("ue_hidden")]; CO, TREE = {}, {}
    def co(me): return CO.get(me.name) if me.name in CO else CO.setdefault(me.name, co_(me))
    def tree(me): return TREE.get(me.name) or TREE.setdefault(me.name, BVHTree.FromPolygons([tuple(v) for v in co(me)], [tuple(p.vertices) for p in me.polygons], epsilon=2e-5))
    class It: pass
    items = []
    for o in obs:
        i = It(); i.o = o; i.me = o.data; i.M = o.matrix_world.copy(); C = co(o.data); c8 = np.array([(x, y, z) for x in (C[:, 0].min(), C[:, 0].max()) for y in (C[:, 1].min(), C[:, 1].max()) for z in (C[:, 2].min(), C[:, 2].max())]); W = c8 @ np.array(i.M)[:3, :3].T + np.array(i.M)[:3, 3]; i.lo, i.hi = W.min(0), W.max(0); i.loose = loose(o); items.append(i)
    grid = collections.defaultdict(list); big = []
    def cells(lo, hi): return [(x, y) for x in range(int(math.floor(lo[0] / CELL)), int(math.floor(hi[0] / CELL)) + 1) for y in range(int(math.floor(lo[1] / CELL)), int(math.floor(hi[1] / CELL)) + 1)]
    for i in items: i.inv = i.M.inverted(); (big.append(i) if (i.hi - i.lo)[:2].max() > 1.0 else [grid[c].append(i) for c in cells(i.lo, i.hi)])
    P = []; F = []
    for q in sup: n = len(P); P += [tuple(S.W @ Vector(p)) for p in q]; F.append((n, n + 1, n + 2, n + 3))
    ST = BVHTree.FromPolygons(P, F, epsilon=2e-5) if sup else None; down = Vector((.0031, .0017, -1)).normalized(); moved = collections.Counter(); left = []; deep = []; tot = 0
    def low(i):
        """lowest corners, one per field of a grid over the thing, in the film's frame"""
        C = co(i.me); A = np.array(i.M); W = C @ A[:3, :3].T + A[:3, 3]; W = W[W[:, 2] < W[:, 2].min() + max(.03, .5 * np.ptp(W[:, 2]))]; lo, hi = W[:, :2].min(0), W[:, :2].max(0); n = 7; g = np.minimum(((W[:, :2] - lo) / np.maximum(hi - lo, 1e-6) * n).astype(int), n - 1); k = g[:, 0] * n + g[:, 1]; o = np.lexsort((W[:, 2], k)); _, f = np.unique(k[o], return_index=True); return W[o[f]]
    def under(i, p, cand, up=.006):
        """height of the first face looking up below p"""
        best = -1e9
        for c in cand:
            if c is i or not (c.lo[0] - .001 <= p[0] <= c.hi[0] + .001 and c.lo[1] - .001 <= p[1] <= c.hi[1] + .001) or c.lo[2] > p[2] + up or c.hi[2] < best: continue
            o = Vector((p[0], p[1], p[2] + up)); inv = c.inv; q = inv @ o; d = inv.to_3x3() @ down; k = d.length; d /= k; t = tree(c.me)
            for _ in range(4):
                h, n, _i, _d = t.ray_cast(q, d, (reach + up) * k)
                if h is None: break
                if n.dot(d) < -.15: best = max(best, (c.M @ h).z); break
                q = h + d * 1e-5
        if ST:
            h, *_ = ST.ray_cast(Vector((p[0], p[1], p[2] + .03)), down, reach + .03)
            if h is not None: best = max(best, h.z)
        return best
    for i in items: i.m = 0.
    for i in sorted((q for q in items if q.loose), key=lambda q: q.lo[2]):
        tot += 1; m = 0.
        for rnd in range(2):
            W = low(i); cand = big + list({id(c): c for k in cells(i.lo, i.hi) for c in grid[k]}.values()); ri = max((c.m for c in cand if c.m > 0 and c is not i and abs(c.hi[2] - c.m - i.lo[2]) < .012 and min(c.hi[0], i.hi[0]) - max(c.lo[0], i.lo[0]) > .015 and min(c.hi[1], i.hi[1]) - max(c.lo[1], i.lo[1]) > .015), default=0.) if rnd == 0 else 0.      # the thing below has just been lifted: look for its top from that much higher, else a tin sinks into the tin under it
            gap = min((p[2] - h for p in W for h in (under(i, p, cand, .006 + ri),) if h > -1e8), default=None)
            if gap is None: gap = min((p[2] - h for p in W for h in (under(i, p, cand, .045),) if h > -1e8), default=None)      # sunk in deep
            if gap is not None and gap > .012 and rnd == 0 and i.me.name.startswith("pk_"):      # it would fall far: perhaps it stands a little too deep IN its board and the search began below the top of it
                z0 = min(p[2] for p in W); Q = [p for p in W if p[2] < z0 + .005]; hs = [(p, h) for p in Q for h in (under(i, p, cand, .030),) if h > p[2] + .001]
                if len(hs) >= .6 * len(Q): gap = min(p[2] - h for p, h in hs); deep.append(i)
            if gap is None or abs(gap - .0003) < .0004: break
            dz = .0003 - gap; i.M = Matrix.Translation((0, 0, dz)) @ i.M; i.inv = i.M.inverted(); i.lo[2] += dz; i.hi[2] += dz; m += dz
        if gap is None: left.append(i)
        if m: i.o.matrix_world = i.M; moved[i.me.name.rsplit("_", 1)[0]] += 1
        i.m = m
    dn = [i.m for i in items if i.loose and i.m < 0]; upw = [i.m for i in items if i.loose and i.m > 0]
    print(f"BY settle: {tot} loose things, {len(dn)} set down (most {-min(dn, default=0) * 1000:.0f} mm), {len(upw)} lifted (most {max(upw, default=0) * 1000:.0f} mm), {len(left)} with nothing under them, {time.time() - t0:.0f} s")
    inv = S.W.inverted(); print('BY   stood in their board, now on it:', len(deep), [(i.o.name[7:], [round(float(x), 2) for x in inv @ Vector(((i.lo + i.hi) / 2))], round(i.m * 1000)) for i in deep[:12]])
    for i in sorted((i for i in items if i.loose and i.m > .016), key=lambda i: -i.m)[:8]: print('BY   far up', i.o.name, [round(float(x), 2) for x in inv @ Vector(((i.lo + i.hi) / 2))], round(i.m * 1000), 'mm')
    for i in left[:3]:
        W = low(i); p = W[W[:, 2].argmin()]; cand = big + [c for k in cells(i.lo, i.hi) for c in grid[k]]; print("BY   why", i.o.name, p.round(3), [(c.o.name, round(p[2] - float(c.hi[2]), 3), [(round(float((c.M @ h[0]).z), 3), round(h[1].z, 2)) for h in (tree(c.me).ray_cast(c.inv @ Vector((p[0], p[1], p[2] + .05)), c.inv.to_3x3() @ down, 9.),) if h[0]]) for c in cand if c is not i and c.lo[0] <= p[0] <= c.hi[0] and c.lo[1] <= p[1] <= c.hi[1] and c.lo[2] < p[2]][:8])
    for i in left[:40]: p = inv @ Vector(((i.lo + i.hi) / 2)); print("BY   nothing under", i.o.name, [round(x, 2) for x in p])
    for i in sorted((i for i in items if i.loose and i.m < -.03), key=lambda i: i.m)[:25]: p = inv @ Vector(((i.lo + i.hi) / 2)); print("BY   far down", i.o.name, [round(x, 2) for x in p], round(i.m * 1000), "mm")
def unmix(S, tol=.0016, most=.026, rounds=220):
    """before settle: tins, jars, bottles and cartons that were placed at random must not stand in each other. Seen from above every hard good is a circle or a rectangle; pairs that overlap turn back towards the line of the shelf
    and move apart, stacks as one, never out of the row they stand in and never more than `most`. Bags may touch. Draws nothing from the shared dice."""
    import json, os; t0 = time.time(); J = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/tex/PAKS.json")); KS = sorted(J, key=len, reverse=True); W = np.array(S.W.inverted()); SH, KIND = {}, {}
    def kind(n):
        if n not in KIND: k = next((q for q in KS if n[3:].startswith(q)), None); KIND[n] = J[k]["kind"] if k else "?"
        return KIND[n]
    G = []      # u, v, half sizes, turn, round, z from, z to, object, plan axis pair
    for o in S.col.objects:
        if o.type != "MESH" or not loose(o) or not o.data.name.startswith("pk_") or o.get("ue_hidden") or kind(o.data.name) in ("bag", "?"): continue
        n = o.data.name
        if n not in SH: C = co_(o.data); lo, hi = C.min(0), C.max(0); m_ = (lo + hi) / 2; SH[n] = (m_, (hi - lo) / 2, [np.hypot(*(C - m_)[:, [i for i in range(3) if i != a]].T).max() for a in range(3)])
        m_, h, rad = SH[n]; M = W @ np.array(o.matrix_world); A = M[:3, :3]; s = np.linalg.norm(A, axis=0); A = A / s; up = int(np.abs(A[2]).argmax())
        if abs(A[2, up]) < .97: continue
        a, b = [i for i in range(3) if i != up]; c = M[:3, :3] @ m_ + M[:3, 3]; ha, hb = h[a] * s[a], h[b] * s[b]; rd = rad[up] * s[a] < 1.10 * max(ha, hb) and abs(ha - hb) < .06 * max(ha, hb); hz = h[up] * s[up]
        G.append([c[0], c[1], ha - tol / 2, hb - tol / 2, math.atan2(A[1, a], A[0, a]), rd, c[2] - hz, c[2] + hz, o])
    n = len(G); X = [g[0] for g in G]; Y = [g[1] for g in G]; T = [g[4] for g in G]; R = [max(g[2], g[3]) if g[5] else math.hypot(g[2], g[3]) for g in G]; X0, Y0, T0 = X[:], Y[:], T[:]
    def pen(i, j):
        """how deep, and the way out from i to j"""
        a, b = G[i], G[j]; dx, dy = X[j] - X[i], Y[j] - Y[i]; d = math.hypot(dx, dy)
        if d > R[i] + R[j]: return 0, 0, 0
        if a[5] and b[5]: return R[i] + R[j] - d, (dx / d if d > 1e-6 else 1.), (dy / d if d > 1e-6 else 0.)
        ax = []
        for g, t in ((a, T[i]), (b, T[j])):
            if not g[5]: c, s = math.cos(t), math.sin(t); ax += [(c, s), (-s, c)]
        if a[5] or b[5]:
            r_, q, t, sx, sy = (a, b, T[j], X[i] - X[j], Y[i] - Y[j]) if a[5] else (b, a, T[i], X[j] - X[i], Y[j] - Y[i]); c, s = math.cos(t), math.sin(t); lx, ly = sx * c + sy * s, -sx * s + sy * c; qx, qy = max(-q[2], min(q[2], lx)), max(-q[3], min(q[3], ly)); ex, ey = lx - qx, ly - qy; l = math.hypot(ex, ey)
            if l > 1e-6: ax.append(((ex * c - ey * s) / l, (ex * s + ey * c) / l))
        best = (9., 0, 0)
        for x, y in ax:
            e = 0.
            for g, t, rr in ((a, T[i], R[i]), (b, T[j], R[j])):
                if g[5]: e += rr
                else: c, s = math.cos(t), math.sin(t); e += g[2] * abs(x * c + y * s) + g[3] * abs(-x * s + y * c)
            k = dx * x + dy * y; p = e - abs(k)
            if p <= 0: return 0, 0, 0
            if p < best[0]: best = (p, x if k >= 0 else -x, y if k >= 0 else -y)
        return best
    cell = collections.defaultdict(list); [cell[int(X[i] // .3), int(Y[i] // .3)].append(i) for i in range(n)]; up_, pairs, near = list(range(n)), [], []
    def root(i):
        while up_[i] != i: up_[i] = up_[up_[i]]; i = up_[i]
        return i
    for (x, y), L in cell.items():
        N = [j for dx in (-1, 0, 1) for dy in (-1, 0, 1) for j in cell.get((x + dx, y + dy), ())]
        for i in L:
            for j in N:
                if j <= i: continue
                d = math.hypot(X[i] - X[j], Y[i] - Y[j]); a, b = G[i], G[j]
                if min(a[7], b[7]) - max(a[6], b[6]) > .006:
                    if d < R[i] + R[j] + 2 * most: pairs.append((i, j))
                    if abs(a[6] - b[6]) < .012 and d < R[i] + R[j] + .05: near.append((i, j))
                elif d < .010 and min(abs(a[7] - b[6]), abs(b[7] - a[6])) < .014: up_[root(i)] = root(j)      # one on top of the other
    grp = [root(i) for i in range(n)]; mem = collections.defaultdict(list); [mem[g].append(i) for i, g in enumerate(grp)]
    def span(i): g = G[i]; c, s = abs(math.cos(T[i])), abs(math.sin(T[i])); return (R[i], R[i]) if g[5] else (g[2] * c + g[3] * s, g[2] * s + g[3] * c)
    row = list(range(n))      # things side by side on one board = one row, its outline is the limit
    def rt(i):
        while row[i] != i: row[i] = row[row[i]]; i = row[i]
        return i
    for i, j in near: row[rt(i)] = rt(j)
    box = {}
    for i in range(n): sx, sy = span(i); q = box.setdefault(rt(i), [9e9, 9e9, -9e9, -9e9]); q[0] = min(q[0], X[i] - sx); q[1] = min(q[1], Y[i] - sy); q[2] = max(q[2], X[i] + sx); q[3] = max(q[3], Y[i] + sy)
    lim = [box[rt(i)] for i in range(n)]; first = [p for p in (pen(i, j)[0] for i, j in pairs) if p > .003]; live = pairs; of = collections.defaultdict(list); [(of[i].append((i, j)), of[j].append((i, j))) for i, j in pairs]
    for k in range(rounds):
        if k == 100: lim = [[l[0] - .0065, l[1] - .0065, l[2] + .0065, l[3] + .0065] for l in lim]; live = pairs      # what is still wedged may use the last millimetres of its board
        push = {}; hit = set()
        for i, j in live:
            p, x, y = pen(i, j)
            if p < .0004: continue
            for q, s in ((i, -1), (j, 1)):
                if not G[q][5]:
                    dv = (T[q] + math.pi / 4) % (math.pi / 2) - math.pi / 4
                    if abs(dv) > .002: T[q] -= dv * .14; hit.add(q)
                a = push.setdefault(grp[q], [0., 0., 0]); a[0] += s * x * p * .5; a[1] += s * y * p * .5; a[2] += 1
        if not push: break
        for g, (dx, dy, c) in push.items():
            c = max(1., c * (.6 if k < 120 else .35)); dx, dy = dx / c, dy / c
            for i in mem[g]:
                sx, sy = span(i); l = lim[i]; dx = min(max(dx, min(0., l[0] - (X[i] - sx)), X0[i] - most - X[i]), max(0., l[2] - (X[i] + sx)), X0[i] + most - X[i]); dy = min(max(dy, min(0., l[1] - (Y[i] - sy)), Y0[i] - most - Y[i]), max(0., l[3] - (Y[i] + sy)), Y0[i] + most - Y[i])
            for i in mem[g]: X[i] += dx; Y[i] += dy; hit.add(i)
        live = list({q for i in hit for q in of[i]})
    last = sorted((p, i, j) for p, i, j in ((pen(i, j)[0], i, j) for i, j in pairs) if p > .003); mv = 0
    for i, g in enumerate(G):
        dx, dy, dt = X[i] - X0[i], Y[i] - Y0[i], T[i] - T0[i]
        if abs(dx) + abs(dy) + abs(dt) < 1e-5: continue
        mv += 1; o = g[8]; o.matrix_world = S.W @ Matrix.Translation((X[i], Y[i], 0)) @ Matrix.Rotation(dt, 4, "Z") @ Matrix.Translation((-X0[i], -Y0[i], 0)) @ S.W.inverted() @ o.matrix_world
    print(f"BY unmix: {n} hard goods in {len(mem)} stacks, {len(first)} pairs over 3 mm in each other (most {max(first, default=0) * 1000:.0f} mm) -> {len(last)} (most {last[-1][0] * 1000 if last else 0:.0f} mm), {mv} moved, {k + 1} rounds, {time.time() - t0:.0f} s")
    for p, i, j in last[::-1][:14]: print("BY   still", round(p * 1000), "mm", G[i][8].name, G[j][8].name, [round(float(q), 2) for q in (X[i], Y[i], G[i][6])])
