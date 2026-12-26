"""plants on the house lots with FLORA's tool -> planting FL_STREET.   python plants.py [lawn|all]   then: cd unreal/tools; ./ue.sh ue_flora.py plant FL_STREET
Names the library does not have yet are left out and listed; run it again when they are there."""
import sys, os, json, math, random, zlib, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../FLORA"), os.path.join(H, "../..")]
import scatter, lots, plan
P = scatter.Planting("FL_STREET", seed=3); PJ = json.load(open(H + "/plants.json")); MISS = {}; LIB = scatter.lib()
def ok(n):
    if LIB.get(n): return True
    MISS[n] = MISS.get(n, 0) + 1; return False
def put(n, x, y, s=1., **k):
    if ok(n): P.put(n, x, y, s_=s, **k)
def mix(d): return {k: v for k, v in d.items() if ok(k)}
beds = {}; [beds.setdefault(b["id"], []).append(b) for b in PJ["beds"]]
STYLE = ["cottage", "neat", "shade", "wild", "bulbs"]
SHRUB = dict(cottage=["lilac", "rose", "hydrangea", "spirea", "viburnum"], neat=["box", "box", "yew", "azalea", "laurel"], shade=["azalea", "laurel", "viburnum", "hosta"], wild=["wild", "lilac", "spirea", "fern"], bulbs=["box", "azalea", "spirea", "purple"])
LOW = dict(cottage={"perennial": 3, "lavender": 2, "tulip_pink": 2, "narcissus": 1}, neat={"tulip_red": 3, "tulip_white": 2, "daffodil": 2}, shade={"hosta": 2, "bluebell": 3, "fern": 1}, wild={"perennial": 2, "daffodil": 3, "bluebell": 2, "dandelion": 1}, bulbs={"tulip_yellow": 3, "tulip_red": 2, "daffodil": 3, "narcissus": 2})
SZ = dict(lilac=.75, viburnum=.75, laurel=.8, wild=.6, purple=.7)
def main():
    lawn_only = "lawn" in sys.argv; G = {}
    for q in PJ["lawns"]:
        id = q["id"]; l = lots.L[id]; r = random.Random(zlib.crc32(id.encode()) + 7); p = [tuple(v) for v in q["poly"]]
        reno, k = l.get("reno"), l["kind"]; front = "dry" if reno or k == "store" else ("mown" if r.random() < .8 else "dry"); W, D = l["w"] / 2, l["d"]
        (a, b, c, d) = p; m = D * .55 if not l.get("film") else 0; f = lambda u, v, t: (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t); L = math.dist(b, c)
        e = lots.edge(l, 0); t = min(.9, max(.1, (D * .30 - e) / (l["back"] - e))); g = "E" if id[0] == "E" else ""; back = "wild" if reno else r.choice(("mown", "mown", "dry", "wild")) if id[0] in "NSEK" else r.choice(("mown", "wild", "dry")); G.setdefault((front, g, r.random() < .5 and front == "mown"), []).append([a, b, f(b, c, t), f(a, d, t)]); G.setdefault((back, g, False), []).append([f(a, d, t), f(b, c, t), c, d])
    av = [b["poly"] for b in PJ["beds"]]
    for (k, g, tall), A in G.items(): P.lawn(A, k, turn=math.radians(-81) if g else 0., avoid=av, high=(1.1, 1.35) if tall else (.85, 1.08))      # one call per kind: fewer cut squares at the lot lines
    if lawn_only: P.save(); return
    for h in PJ["hedge"]:
        if ok("hedge"): P.hedge(h["line"], h=h["h"], plant="hedge" if zlib.crc32(str(h["line"][0][1]).encode()) % 3 else ("beech" if ok("beech") else "hedge"))
    for id, B in beds.items():
        r = random.Random(zlib.crc32(id.encode()) + 17); st = STYLE[zlib.crc32(id.encode()) % 5]; l = lots.L[id]
        for b in B:
            q = np.array(b["poly"]); n = len(q) // 2; back, front = q[:n], q[n:][::-1]; s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(back, axis=0).T))]); x = r.uniform(.3, .6)
            if b["side"] < 4:                                    # shrubs in a row at the wall with gaps, low plants in front
                while x < s[-1] - .3:
                    k = r.choice(SHRUB[st]); i = np.interp(x, s, np.arange(n)); j = int(min(i, n - 2)); w = i - j; A = back[j] * (1 - w) + back[j + 1] * w; F = front[min(j, len(front) - 1)]; p = A + (F - A) * r.uniform(.42, .55); g = SZ.get(k, 1.) * r.uniform(.8, 1.1); put(k, p[0], p[1], g); x += r.uniform(.95, 1.7)
            low = mix(LOW[st]) if r.random() < .85 else {}
            if low: P.bed([tuple(v) for v in ([*(back * .45 + front[:n] * .55)] + [*front[:n][::-1]] if b["side"] < 4 and len(front) == n else q)], low, spacing=.26, clear=-.5)
    for x, y, z in PJ["pot"]: k = random.Random(int(x * 100)).choice(["gerbera", "perennial", "lavender", "box"]); put(k, x, y, .62, z=z - .03)
    for x, y in PJ["veg"]: put("salad" if ok("salad") else "perennial", x, y, .55)
    P.save(); print("missing in the library:", MISS)
if __name__ == "__main__": main()
