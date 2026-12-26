"""plots.py: ten plots of 100 x 100 m, 600 m apart, in one test map: what does each kind of plant cost? -> planting FLPLOT, shots_plots.json. python plots.py; ./go.sh "plant FLPLOT test" Test_FLPLOT shots_plots.json; python plots.py table"""
import sys, json, re, numpy as np, scatter; ROOT = scatter.ROOT
STEP = 600.; r = np.random.default_rng(5); L = scatter.lib()
def grid(d, a=50., jit=.0): k = np.arange(-a + d / 2, a, d); x, y = [q.ravel() for q in np.meshgrid(k, k)]; return x + r.uniform(-jit, jit, len(x)) * d, y + r.uniform(-jit, jit, len(x)) * d
def fill(P, cx, plants, d, jit=.38, q90=False, size=(.85, 1.15), p=None):
    x, y = grid(d, jit=0 if q90 else jit); M = [m for n in plants for m in L[n]]; i = r.integers(0, len(M), len(x)); rz = r.integers(0, 4, len(x)) * np.pi / 2 if q90 else r.uniform(0, 6.28, len(x)); s = np.full(len(x), 1.03) if q90 else r.uniform(*size, len(x))
    if p: k = r.random(len(x)) < p; x, y, i, rz, s = x[k], y[k], i[k], rz[k], s[k]
    for j in np.unique(i): m = i == j; P.add(M[j], x[m] + cx, y[m], np.zeros(m.sum()), rz[m], s[m])
    return len(x)
TREES = ["maple", "oak", "birch", "linden", "spruce", "hornb"]
def build(P):
    w = lambda c: fill(P, c, TREES, 6.2); g = lambda k, d=1.: (lambda c: fill(P, c, [k], d, q90=True))
    wood = lambda c: w(c) + fill(P, c, ["young", "hazel"], 7, p=.6) + fill(P, c, ["wild", "bramble"], 5, p=.5) + fill(P, c, ["fern"], 1.6, p=.4) + fill(P, c, ["bluebell"], .8, p=.3) + fill(P, c, ["L_oak", "L_maple", "ivyground"], 1.2, p=.6) + fill(P, c, ["tuft", "G_edge"], 1., p=.4)
    A = [("empty", lambda c: 0), ("mown", g("G_mown")), ("wild", g("G_wild")), ("meadow", g("G_meadow", 2.)), ("trees", w), ("trees+mown", lambda c: w(c) + g("G_mown")(c)), ("bushes", lambda c: fill(P, c, ["lilac", "laurel", "viburnum", "wild"], 3.16)), ("ferns", lambda c: fill(P, c, ["fern", "nettle"], 1.)), ("flowers", lambda c: fill(P, c, ["tulip", "daffodil"], .5)), ("creek wood", wood)]
    return [(n, k * STEP, f(k * STEP)) for k, (n, f) in enumerate(A)]
if __name__ == "__main__":
    if "table" in sys.argv:
        T = json.load(open(ROOT + "/world/src/FLORA/plots.json")); R = open(ROOT + "/checks/FLORA/plots/report.txt").read(); ms = {}
        for l in R.splitlines():
            m = re.match(r"(\S+)\s.*?quiet quarter\s*([\d.]+)", l)
            if m: ms[m[1]] = float(m[2])
        print(R[:600] if not ms else "")
        [print(f"  {k:28s} {v}") for k, v in ms.items() if "." in k]
        for n, c, k in T: a = [ms.get(f"{n.replace(' ', '_')}_{v}") for v in ("edge", "in")]; b = [ms.get(f"empty_{v}") for v in ("edge", "in")]; print(f"{n:12s} n {k:6d}   gpu edge {a[0]}  in {a[1]}   over empty {[round(p - q, 2) if p and q else None for p, q in zip(a, b)]}   per 1000: {[round((p - q) / k * 1000, 3) if p and q and k else None for p, q in zip(a, b)]}")
    else:
        P = scatter.Planting("FLPLOT", 5); T = build(P); P.T = []; P.save(); json.dump(T, open(ROOT + "/world/src/FLORA/plots.json", "w")); S = []
        for n, c, k in T: n = n.replace(" ", "_"); S += [dict(name=n + "_edge", pos=[c, -54, 1.68], fwd=[.05, 1, -.03]), dict(name=n + "_in", pos=[c + .5, -3, 1.68], fwd=[.4, 1, 0])]
        by = {q["name"]: q for q in S}; V = [("base", []), ("wind0", ["r.Nanite.ProgrammableRaster 0"]), ("px2", ["r.Nanite.ProgrammableRaster 1", "r.Nanite.MaxPixelsPerEdge 2"]), ("vsm+1", ["r.Nanite.MaxPixelsPerEdge 1", "r.Shadow.Virtual.ResolutionLodBiasDirectional 1"]), ("sh0", ["ShowFlag.DynamicShadows 0"])]
        for k, c in V: S += [dict(by[n], name=n + "." + k, cmds=c) for n in ("trees+mown_in", "creek_wood_in", "mown_in")]
        S = [dict(q, up=[0, 0, 1], hfov=78, ev=-2.6) for q in [dict(S[-1], name="warm")] + S]; json.dump(dict(out=ROOT + "/checks/FLORA/plots", settle=110, measure=60, profile=True, shots=S), open(ROOT + "/world/src/FLORA/shots_plots.json", "w"), indent=1); print(T, len(S))
