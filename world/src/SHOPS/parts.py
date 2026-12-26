"""Things the shops share, each made once and placed many times. Every function returns a list of meshes (origin = middle of the base)"""
from room import *
_P = {}
def _slug(q):
    """short name that stays the same from build to build: Unreal then only imports what changed"""
    import hashlib, re; w = "_".join(re.sub(r"[^A-Za-z0-9]+", "", str(x)) for x in q[1] if isinstance(x, (str, int)))[:28]; return (w + "_" if w else "") + hashlib.md5(repr(q).encode()).hexdigest()[:4]
def once(f):
    def g(*a, **k):
        q = (f.__name__, a, tuple(sorted(k.items())))
        if q not in _P: b = B(); f(b, *a, **k); _P[q] = [x.mesh(f"p_{f.__name__}_{_slug(q)}{'' if i == 0 else '_g'}") for i, x in enumerate(split(b))]
        return _P[q]
    return g
def split(b):
    """glass goes into its own mesh"""
    gi = [i for i, q in enumerate(b.mats) if q.get("ue") == "glass"]
    if not gi or len(gi) == len(b.mats): return [b]
    out = []
    for want in (False, True):
        n = B(); off = np.cumsum([0] + [len(p) for p in b.P])
        for k in range(len(b.P)):
            if (b.M[k][0] in gi) == want: n.P.append(b.P[k]); n.F.append(b.F[k]); n.L.append(b.L[k] - off[k] + n.n); n.N.append(b.N[k]); n.U.append(b.U[k]); n.C.append(b.C[k]); n.M.append(np.full(len(b.M[k]), n.mi(b.mats[b.M[k][0]]))); n.n += len(b.P[k])
        out.append(n)
    return out
@once
def cup(b, mat="ceramic", fill=0., r=.041, h=.058, band=None):
    b.lathe([(0, .003), (r * .5, .003), (r * .56, 0), (r * .62, .002), (r * .66, .008), (r * .9, h * .45), (r, h - .001), (r - .0012, h + .0004), (r - .003, h - .001), (r * .88 - .002, h * .45), (r * .6, .011), (0, .009)], m(mat), seg=36, sharp=70); p = [(r * .93 + .021 * math.sin(a), 0, h * .55 + .017 * math.cos(a)) for a in np.linspace(.05, math.pi - .1, 9)]; b.tube(p, [.0042, .0036, .0033, .0033, .0033, .0033, .0036, .004, .005], m(mat), seg=8)
    if band: b.lathe([(r * .965 + .0004, h * .74), (r * .988 + .0004, h * .86)], m(band), seg=36)
    if fill: q = r * .6 + (r * .36) * fill; z = .011 + (h - .014) * fill; b.lathe([(q, z - .0004), (q * .96, z), (q * .8, z + .0003), (0, z + .0003)], m("coffee"), seg=30); b.lathe([(q * .82, z + .0006), (q * .6, z + .0016), (0, z + .0014)], m("foam"), seg=24)
@once
def saucer(b, mat="ceramic", r=.074): b.lathe([(0, .002), (r * .42, .002), (r * .46, 0), (r * .5, .003), (r * .8, .009), (r, .017), (r - .001, .0185), (r * .8, .0115), (r * .5, .0055), (r * .45, .0045), (0, .0045)], m(mat), seg=40, sharp=60)
@once
def plate(b, mat="ceramic", r=.105): b.lathe([(0, .002), (r * .5, .002), (r * .55, 0), (r * .6, .003), (r * .72, .010), (r, .019), (r - .001, .021), (r * .72, .0125), (r * .62, .006), (0, .005)], m(mat), seg=44, sharp=60)
@once
def spoon(b): 
    b.sheet(lambda a, c: ((a - .5) * (.0035 + .003 * abs(c - .5)) if c < .74 else (a - .5) * .028 * math.sin(math.pi * min(1, max(0.02, (c - .72) / .28))), .13 * c, .0035 + .006 * (c - .5) ** 2 - (.0035 * math.sin(math.pi * min(1, max(0, (c - .74) / .26))) if c > .74 else 0) * (1 - abs(2 * a - 1))), 4, 22, m("steel"), two=.0012)
@once
def glassw(b, h=.12, r=.034, water=.55): b.lathe([(0, 0), (r * .8, 0), (r * .85, .002), (r, h), (r - .0015, h), (r * .82, .007), (0, .006)], m("glass_jar"), seg=30); water and b.lathe([(0, .0065), (r * .815, .0075), (r * .8 + r * .17 * water, h * water), (0, h * water)], m("water"), seg=30)
@once
def jar(b, h=.2, r=.055, fill="beans", lid="wood_pale", level=.75):
    b.lathe([(0, 0), (r * .92, 0), (r, .006), (r, h * .86), (r * .84, h * .95), (r * .84, h), (r * .81, h), (r * .81, h * .95), (r * .965, h * .855), (r * .965, .009), (0, .005)], m("glass_jar"), seg=30); c = dict(beans="ground_beans", flour="white", sugar="white", oats="oats", cocoa="coffee", tea="ground_tea", pasta="oats").get(fill, fill); z = h * .86 * level; b.lathe([(0, .0055), (r * .945, .0095), (r * .945, z), (r * .7, z + .004), (r * .3, z + .008), (0, z + .007)], m(c), seg=24); b.cyl(r * .87, .024, (0, 0, h), m(lid), seg=30, b=.004)
@once
def tin(b, key, sheet="CAFE", h=.12, r=.045, lid="tin", uvw=1.):
    q, D_ = atlas(sheet); v = D_[key]; b.lathe([(r, .004), (r, h - .004)], q, seg=30, uvr=(v[0], v[1], v[0] + (v[2] - v[0]) * uvw, v[3])); b.lathe([(0, 0), (r - .002, 0), (r + .001, .002), (r, .005)], m(lid), seg=30); b.lathe([(r, h - .005), (r + .0015, h - .003), (r + .0005, h), (r - .003, h - .001), (r - .005, h - .003), (0, h - .003)], m(lid), seg=30)
@once
def tealid(b, key, sheet="CAFE", h=.13, r=.05): 
    q, D_ = atlas(sheet); v = D_[key]; b.lathe([(r, .002), (r, h)], q, seg=30, uvr=tuple(v[:4])); b.lathe([(0, 0), (r, 0), (r, .003)], m("tin"), seg=30); b.lathe([(r + .0015, h - .02), (r + .0015, h + .006), (r - .003, h + .010), (r * .5, h + .012), (r * .46, h + .018), (.0, h + .019)], m("brass"), seg=30)
@once
def bag(b, key, sheet="CAFE", w=.095, h=.21, d=.062):
    """paper bag of coffee, top folded over"""
    q, D_ = atlas(sheet); v = D_[key]; c = m("card")
    def side(sg, mm, uv): b.sheet(lambda a, e: ((a - .5) * w * (1 - .02 * math.sin(e * 9)), sg * (d / 2 * (1 - max(0, e - .72) / .28 * .86) + .004 * math.sin(math.pi * a) * math.sin(math.pi * e)), e * h) if sg < 0 else ((.5 - a) * w, d / 2 * (1 - max(0, e - .72) / .28 * .86) + .004 * math.sin(math.pi * a) * math.sin(math.pi * e), e * h), 6, 10, mm, uv)
    side(-1, q, tuple(v[:4])); side(1, q, tuple(v[:4])); s0 = (v[0] + .001, v[1] + .001, v[0] + .003, v[3] - .001)
    for sg in (-1, 1): b.sheet(lambda a, e: (sg * w / 2, sg * (a - .5) * d * (1 - max(0, e - .72) / .28 * .86), e * h), 2, 10, q, s0)
    b.box((w + .002, .012, .022), (0, 0, h), c); b.box((w * .8, .013, .004), (0, 0, h - .004), m("tin"))
@once
def cakestand(b, r=.15, h=.11, dome=False, mat="ceramic"):
    b.lathe([(0, 0), (r * .5, 0), (r * .52, .004), (r * .3, .014), (.016, .035), (.013, h * .6), (.022, h - .012), (r * .7, h - .006), (r, h - .001), (r + .003, h + .004), (r - .002, h + .005), (r - .006, h + .002), (0, h + .002)], m(mat), seg=48, sharp=50)
    if dome: R = r * .93; H = .15; b.lathe([(R, h + .003), (R, h + H * .45), (R * .93, h + H * .72), (R * .7, h + H * .92), (R * .3, h + H), (.012, h + H + .002), (.010, h + H + .012), (.018, h + H + .024), (0, h + H + .034)], m("glass"), seg=48, sharp=80)
@once
def bell(b): b.lathe([(0, 0), (.040, 0), (.042, .004), (.038, .010), (0, .011)], m("wood_red"), seg=36); b.lathe([(.034, .014), (.035, .016), (.031, .030), (.020, .043), (.006, .049), (0, .0495)], m("brass"), seg=36); b.lathe([(.0335, .0100), (.0350, .0145), (.0330, .0165)], m("brass"), seg=36); b.cyl(.004, .014, (0, 0, .046), m("chrome"), seg=12); b.cyl(.007, .005, (0, 0, .057), m("chrome"), seg=16, b=.002)
@once
def milkjug(b, k=1.): b.lathe([(0, 0), (.036 * k, 0), (.038 * k, .003), (.040 * k, .03 * k), (.033 * k, .07 * k), (.034 * k, .095 * k), (.0325 * k, .095 * k), (.031 * k, .07 * k), (.037 * k, .03 * k), (0, .006)], m("chrome"), seg=30, sharp=60); b.tube([(.034 * k, 0, .085 * k), (.06 * k, 0, .078 * k), (.063 * k, 0, .045 * k), (.040 * k, 0, .025 * k)], .003, m("chrome"), seg=8)
@once
def napkins(b): b.box((.11, .07, .05), (0, 0, .025), m("steel"), b=.004); [b.box((.10, .0015, .10), (0, -.018 + i * .0036, .055), m("paper"), rot=(R.uniform(-3, 3), 0, 0), b=.0003) for i in range(11)]
@once
def sugar(b): b.lathe([(0, 0), (.032, 0), (.034, .003), (.030, .06), (.036, .10), (.034, .10), (.028, .06), (.031, .006), (0, .005)], m("glass_jar"), seg=28); b.lathe([(0, .006), (.030, .008), (.0275, .06), (0, .063)], m("white"), seg=24); b.lathe([(.037, .096), (.037, .108), (.024, .122), (.006, .126), (.006, .145), (.0045, .145), (0, .13)], m("chrome"), seg=28)
@once
def bistro(b, r=.33, h=.74, top="marble"):
    b.cyl(r, .022, (0, 0, h - .022), m(top), seg=60, b=.004); b.lathe([(r + .001, h - .024), (r + .006, h - .020), (r + .006, h - .004), (r + .001, h - .001)], m("brass"), seg=60); b.lathe([(.05, h - .03), (.05, h - .05), (.024, h - .075), (.022, .30), (.033, .27), (.022, .24), (.026, .12), (.06, .085), (.06, .06)], m("iron"), seg=24)
    for a in range(3):
        t = math.radians(a * 120 + 30); P_ = [(.05, .10), (.13, .085), (.21, .03), (.25, .012), (.27, .016)]; b.tube([(math.cos(t) * x, math.sin(t) * x, z) for x, z in P_], [.016, .014, .012, .014, .010], m("iron"), seg=8)
    for a in range(4): t = math.radians(a * 90); b.box((r * 1.5, .03, .006), (0, 0, h - .026), m("iron"), rot=a * 45)
@once
def grinder(b, col="plastic_black"):
    b.box((.17, .24, .035), (0, 0, .0175), m(col), b=.008); b.box((.13, .13, .24), (0, .045, .155), m(col), b=.022); b.box((.11, .20, .10), (0, .01, .32), m(col), b=.02); b.lathe([(.05, 0), (.055, .02), (.05, .03)], m("chrome"), (0, -.02, .37), seg=28); b.lathe([(.045, .0), (.05, .02), (.088, .15), (.09, .20), (.088, .20), (.048, .02)], m("glass_jar"), (0, -.02, .395), seg=32); b.lathe([(0, .0), (.045, .01), (.076, .115), (.04, .125), (0, .13)], m("ground_beans"), (0, -.02, .40), seg=24); b.cyl(.091, .014, (0, -.02, .595), m("plastic_black"), seg=32); b.lathe([(.016, .0), (.03, .05), (.032, .07)], m("steel"), (0, -.075, .19), seg=20); b.box((.05, .07, .012), (0, -.075, .135), m("chrome"), b=.002); b.lathe([(0, 0), (.028, 0), (.03, .01), (.03, .03), (.027, .03), (.027, .006), (0, .005)], m("steel"), (0, -.08, .14), seg=24); b.tube([(0, -.105, .15), (0, -.2, .145)], [.010, .014], m("plastic_black"), seg=12); b.cyl(.012, .006, (.045, -.095, .33), m("led"), rot=(90, 0, 0), seg=12)
@once
def espresso(b, col="enamel_green"):
    """two group machine, 0.80 wide. Barista side = -y"""
    c, ch, bl, st = m(col), m("chrome"), m("plastic_black"), m("steel"); W = .80
    for x in (-.34, .34): [b.lathe([(.02, 0), (.022, .012), (.014, .03), (.014, .05)], bl, (x, y, 0), seg=16) for y in (-.2, .2)]
    b.box((W, .50, .075), (0, 0, .085), c, b=.018); b.box((W - .06, .22, .012), (0, -.15, .128), ch, b=.003); [b.box((.004, .20, .006), (-.35 + i * .0175, -.15, .136), st, b=.001) for i in range(41)]
    b.box((W, .24, .30), (0, .13, .27), c, b=.03); b.box((W - .1, .012, .20), (0, .005, .26), ch, b=.003)
    prof = [(-.25, .36), (-.262, .40), (-.25, .455), (-.21, .485), (.24, .485), (.25, .47), (.25, .36)]      # rounded head
    pts = [(y, z) for y, z in prof]; 
    with b.at((-W / 2, 0, 0), (0, 0, 0)): b.prism([(z, y) for y, z in pts], W, c, rot=(0, 90, 0), loc=(0, 0, 0), b=.006) if False else None
    b.box((W, .46, .10), (0, .02, .425), c, b=.032); b.box((W - .05, .014, .055), (0, -.212, .425), ch, b=.004)
    for x in (-.19, .19):      # groups
        b.lathe([(0, .0), (.036, 0), (.038, .004), (.038, .035), (.030, .05), (.030, .09)], ch, (x, -.13, .285), seg=30); b.lathe([(.034, 0), (.036, .003), (.036, .020), (.034, .023)], ch, (x, -.13, .262), seg=30); b.tube([(x, -.165, .272), (x, -.20, .268), (x, -.31, .255)], [.009, .012, .014], bl, seg=12); b.tube([(x, -.13, .262), (x, -.13, .245), (x - .015, -.13, .232)], .006, ch, seg=8); b.tube([(x, -.13, .245), (x + .015, -.13, .232)], .006, ch, seg=8)
        for i in range(4): b.cyl(.008, .005, (x - .045 + i * .03, -.219, .425), m("glow_green") if i == 1 and x > 0 else st, rot=(90, 0, 0), seg=14)
    for x in (-.365, .365): b.tube([(x, -.2, .38), (x, -.245, .37), (x * 1.01, -.262, .30), (x * .985, -.255, .175)], .0045, ch, seg=10); b.lathe([(0, -.012), (.018, -.012), (.02, -.004), (.02, .01), (.012, .014)], bl, (x, -.225, .455), rot=(90, 0, 0), seg=20)
    for x in (-.04, .04): b.lathe([(0, .008), (.022, .008), (.026, .01), (.026, 0), (0, 0)], ch, (x, -.219, .425), rot=(90, 0, 0), seg=28); b.lathe([(0, .009), (.021, .009)], m("white"), (x, -.2195, .425), rot=(90, 0, 0), seg=24); b.box((.002, .001, .015), (x + .004, -.2292, .430), m("plastic_red"), rot=(0, 30, 0), b=.0002)
    for y in (-.19, .22): b.tube([(-.38, y, .49), (-.38, y, .53), (.38, y, .53), (.38, y, .49)], .005, ch, seg=8)
    for x in (-.38, .38): b.tube([(x, -.19, .53), (x, .22, .53)], .005, ch, seg=8)
    b.text("Halcyon", "Lobster-Regular.ttf", .055, (0, -.2205, .372) if False else (0, -.0015, .305), m("chalk_line"), depth=.002)
@once
def socket(b): b.box((.08, .008, .12), (0, -.004, 0), m("plastic_white"), b=.003); [b.box((.034, .003, .03), (0, -.0085, z), m("plastic_white"), b=.004, col=(.85, .85, .85)) for z in (-.022, .022)]; [b.box((.003, .001, .009), (x, -.0103, z), m("black"), b=.0002) for z in (-.02, .024) for x in (-.007, .007)]
@once
def switch(b): b.box((.08, .008, .12), (0, -.004, 0), m("brass"), b=.003); b.box((.012, .012, .024), (0, -.010, .002), m("plastic_white"), rot=(18, 0, 0), b=.002)
@once
def clock(b, r=.17, rim="wood_red"):
    b.lathe([(0, .0), (r, 0), (r + .012, .01), (r + .014, .03), (r + .004, .042), (r - .008, .040), (r - .012, .022), (r - .016, .012), (0, .012)], m(rim), rot=(90, 0, 0), seg=60, sharp=50); b.lathe([(0, .0225), (r - .012, .0225)], m("paper"), rot=(90, 0, 0), seg=48)
    for i in range(12): a = math.radians(i * 30); b.text(["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"][i], "LibreBaskerville[wght].ttf", r * .2, (math.sin(a) * r * .74, -.0235, math.cos(a) * r * .74), m("black"), depth=.0006, rot=(0, math.degrees(a), 0), res=2)
    for a, l, w in ((305, .48, .009), (48, .72, .006)): t = math.radians(a); b.box((w, .001, r * l), (math.sin(t) * r * l * .4, -.026, math.cos(t) * r * l * .4), m("black"), rot=(0, a, 0), b=.0003)
@once
def frame(b, key, sheet, w, wood="wood_red", fw=.022, mountt=None):
    q, D_ = atlas(sheet); h = w / D_[key][4]; b.card(w, h, (0, -.008, 0), q, uv=tuple(D_[key][:4]), t=.004)
    for x in (-1, 1): b.box((fw, .02, h + 2 * fw), (x * (w + fw) / 2, -.010, 0), m(wood), b=.004)
    for z in (-1, 1): b.box((w, .02, fw), (0, -.010, z * (h + fw) / 2), m(wood), b=.004)
@once
def doorbell(b):
    """brass bell on a curled spring, hung over a shop door (y=0 is the wall)"""
    b.box((.03, .004, .07), (0, -.002, 0), m("brass"), b=.001); p = [(0, -.004, .02), (0, -.03, .045), (0, -.08, .05), (0, -.12, .03)]; t = [(0, -.12 + .016 * math.sin(a) * (1 - a / 30), .014 + .016 * math.cos(a) * (1 - a / 30) - a * .0006) for a in np.linspace(0, 14, 40)]; b.tube(p + t, .0016, m("brass"), seg=6); b.lathe([(0, .0), (.006, 0), (.012, -.006), (.018, -.028), (.029, -.044), (.030, -.047), (.027, -.046), (.016, -.028), (.0, -.008)], m("brass"), (0, -.125, -.005), seg=28); b.lathe([(0, -.005), (.005, 0), (0, .005)], m("iron"), (0, -.125, -.047), seg=10)
@once
def radiator(b, w=.9, h=.6): n = int(w / .06); [(b.box((.046, .13, h - .12), ((i - n / 2 + .5) * .06, -.08, .08 + (h - .12) / 2), m("enamel_cream"), b=.02)) for i in range(n)]; [b.tube([(-w / 2, -.08, z), (w / 2, -.08, z)], .02, m("enamel_cream"), seg=12) for z in (.12, h - .08)]; b.tube([(w / 2, -.08, .12), (w / 2 + .06, -.08, .12), (w / 2 + .06, -.08, 0)], .010, m("copper"), seg=10); b.cyl(.018, .05, (w / 2 + .06, -.08, .10), m("chrome"), seg=16)
@once
def cardstand(b, key, sheet, w=.075): q, D_ = atlas(sheet); h = w / D_[key][4]; b.card(w, h, (0, 0, h / 2 + .006), q, rot=(-12, 0, 0), uv=tuple(D_[key][:4]), t=.0008); b.box((.03, .014, .008), (0, .002, .004), m("wood_pale"), b=.001)
@once
def newspaper(b, w=.30):
    """folded paper lying flat, front page up, top away from the reader (+y)"""
    q, D_ = atlas("CAFE"); v = D_["news"]; h = w / v[4]; o = lambda a, e: .007 + .004 * math.sin(a * 5 + 1) * (1 - e) + .006 * max(0, a - .82) / .18
    b.sheet(lambda a, e: ((a - .5) * w, (e - .5) * h, o(a, e)), 14, 14, q, tuple(v[:4])); v2 = D_["news2"]
    for k in range(5): b.sheet(lambda a, e: ((a - .5) * (w + .001 * k), (e - .5) * h - .0012 * k, o(a, e) - .0011 * (k + 1)), 10, 10, m("paper"), (0, 0, w, h), two=.0003)
    b.sheet(lambda a, e: ((a - .5) * w + .012, (e - .5) * h - .01, .0008 + .001 * a), 8, 8, q, tuple(v2[:4]))
@once
def crumbs(b, n=26, seed=1): r = random.Random(seed); [b.box((r.uniform(.0012, .005),) * 3, (r.gauss(0, .03), r.gauss(0, .025), .0065), m("foam"), rot=(r.uniform(0, 90), r.uniform(0, 90), 0), b=.0004) for _ in range(n)]
@once
def cushion(b, w=.42, d=.42, h=.07, mat="leather_green"): b.sheet(lambda a, e: ((a - .5) * w * (1 - .02 * (2 * e - 1) ** 2), (e - .5) * d * (1 - .02 * (2 * a - 1) ** 2), h * (1 - max(abs(2 * a - 1), abs(2 * e - 1)) ** 7) * (.8 + .2 * math.cos((a - .5) * 3) * math.cos((e - .5) * 3))), 18, 18, m(mat), (0, 0, w, d)); b.tube([(-w / 2, -d / 2, .006), (w / 2, -d / 2, .006), (w / 2, d / 2, .006), (-w / 2, d / 2, .006)], .006, m(mat), seg=6, closed=True)

# ---------------------------------------------------------------- goods with printed labels (HARDWARE, GROCER)
def lab(sheet, key): q, D_ = atlas(sheet); return q, tuple(D_[key][:4]), D_[key][4]
@once
def paintcan(b, key, sheet="HARDWARE", r=.083, h=.185):
    q, v, _ = lab(sheet, key); t = m("tin"); b.lathe([(r, .010), (r, h - .012)], q, seg=36, uvr=v); b.lathe([(0, .004), (r - .004, .004), (r - .003, 0), (r + .0015, .002), (r + .0015, .008), (r, .011)], t, seg=36); b.lathe([(r, h - .013), (r + .002, h - .009), (r + .002, h - .001), (r - .002, h), (r - .006, h - .004), (r - .016, h - .004), (r - .018, h - .001), (r - .022, h - .001), (r - .024, h - .006), (0, h - .006)], t, seg=36, sharp=50)
    for s in (-1, 1): b.lathe([(.011, 0), (.010, .004), (0, .005)], t, (s * r, 0, h * .80), rot=(0, 90 * s, 0), seg=12)
    b.tube([(math.cos(a) * (r + .004), -.05 * math.sin(a) - .006, h * .80 - math.sin(a) * .062) for a in np.linspace(0, math.pi, 17)], .0013, m("steel"), seg=5)
@once
def can(b, key, sheet="GROCER", r=.0372, h=.102):
    q, v, _ = lab(sheet, key); t = m("tin"); z = (h - 2 * math.pi * r / _) / 2; b.lathe([(r, z), (r, h - z)], q, seg=26, uvr=v); [b.lathe(p, t, seg=26, sharp=50) for p in ([(0, .003), (r - .003, .003), (r - .002, 0), (r + .0012, .001), (r + .0012, .004), (r - .0004, .006), (r - .0004, z)], [(r - .0004, h - z), (r - .0004, h - .006), (r + .0012, h - .004), (r + .0012, h - .001), (r - .002, h), (r - .004, h - .003), (r * .7, h - .003), (r * .68, h - .0035), (0, h - .0035)])]
@once
def boxp(b, key, sheet="GROCER", w=.19, d=.06, lie=False):
    """printed carton: picture on front and back, sides in the colour of the picture's edge"""
    q, v, a = lab(sheet, key); h = w / a
    if lie: b.box((w, d, h), (0, 0, h / 2), q, uv=v, b=.0015); b.prism([(-w / 2 + .001, -d / 2 + .001), (w / 2 - .001, -d / 2 + .001), (w / 2 - .001, d / 2 - .001), (-w / 2 + .001, d / 2 - .001)], .0008, q, loc=(0, 0, h - .0002), uvpic=v); return
    b.box((w, d / 2, h), (0, -d / 4, h / 2), q, uv=v, b=.0015)
    with b.at((0, 0, 0), 180): b.box((w, d / 2, h), (0, -d / 4, h / 2), q, uv=v, b=.0015)
def patch(b, q, v, r, w, z0, z1, k=1.004): an = w / r / 2; b.sheet(lambda a, e: (r * k * math.sin((a - .5) * 2 * an), -r * k * math.cos((a - .5) * 2 * an), z0 + (z1 - z0) * e), 12, 1, q, v)
@once
def jarl(b, key, col, sheet="GROCER", r=.041, h=.115, lid="#8c2a22", level=.86):
    """jam jar: glass, filling in its own colour, printed label, lid"""
    q, v, a = lab(sheet, key); b.lathe([(0, 0), (r * .9, 0), (r, .006), (r, h * .74), (r * .86, h * .86), (r * .86, h * .90)], m("glass_jar"), seg=28); f = m("plastic_white"); fc = mats.hexl(col); b.lathe([(0, .004), (r * .88, .004), (r * .965, .009), (r * .965, h * .74 * level), (0, h * .74 * level)], f, seg=28, col=fc); w = .072; patch(b, q, v, r, w, h * .36 - w / a / 2, h * .36 + w / a / 2)
    b.lathe([(r * .89, h * .86), (r * .92, h * .862), (r * .92, h * .985), (r * .89, h), (0, h - .001)], m("enamel_white"), seg=28, col=mats.hexl(lid))
@once
def bottle(b, key, col, sheet="GROCER", r=.039, h=.265, cap="#d8b04a", glass="glass_jar", long=1.):
    q, v, a = lab(sheet, key); b.lathe([(0, .002), (r * .85, 0), (r, .008), (r, h * .55), (r * .8, h * .68), (r * .40, h * .82 * long), (r * .36, h * .94), (r * .40, h * .95), (r * .38, h * .97)], m(glass), seg=26, sharp=60); b.lathe([(0, .006), (r * .93, .010), (r * .95, h * .55), (r * .75, h * .68), (r * .42, h * .78), (0, h * .78)], m("plastic_white"), seg=24, sharp=60, col=mats.hexl(col)); w = .078; patch(b, q, v, r, w, h * .31 - w / a / 2, h * .31 + w / a / 2); b.cyl(r * .42, h * .05, (0, 0, h * .955), m("enamel_white"), seg=20, col=mats.hexl(cap))
@once
def carton(b, key, sheet="GROCER", w=.095):
    q, v, a = lab(sheet, key); h = w / a * 1.0; b.box((w, w / 2, h), (0, -w / 4, h / 2), q, uv=v, b=.001)
    with b.at((0, 0, 0), 180): b.box((w, w / 2, h), (0, -w / 4, h / 2), q, uv=v, b=.001)
    c = (v[0] + .003, v[3] - .006, v[2] - .003, v[3] - .002); g = .045
    for s in (-1, 1): b.sheet(lambda x, e: ((x - .5) * w * s * -1, s * w / 2 * (1 - e * .97), h + g * e), 1, 2, q, c); b.raw([(s * w / 2, -w / 2, h), (s * w / 2, w / 2, h), (s * w / 2 * .7, 0, h + g)], [(0, 1, 2) if s > 0 else (2, 1, 0)], [(s, 0, .3)] * 3, [(c[0], c[1])] * 3, q, (.8, .8, .8))
    b.box((w, .003, .016), (0, 0, h + g + .005), q, uv=c, b=.0005)
@once
def sack(b, key, sheet="HARDWARE", w=.42, h=.60, d=.15, lie=False):
    """full paper sack; lie = on its back, picture up"""
    q, v, a = lab(sheet, key); X = (lambda x, y, z: (x, z - h / 2, -y + d / 2)) if lie else (lambda x, y, z: (x, y, z)); f = lambda a_, e: max(.0, 1 - abs(2 * a_ - 1) ** 3.2) ** .5 * max(0, 1 - abs(2 * e - 1) ** 5) ** .5
    for s in (-1, 1): b.sheet(lambda a_, e: X((a_ - .5) * w * -s * (1 - .05 * math.sin(math.pi * e)), s * (d / 2 * f(a_, e) + .003 + .004 * math.sin(a_ * 19 + e * 7) * f(a_, e)), e * h), 18, 22, q, v if s < 0 else (v[2], v[1], v[0], v[3]))
@once
def packet(b, key, sheet="HARDWARE", w=.085, t=.004): q, v, a = lab(sheet, key); b.card(w, w / a, (0, 0, w / a / 2), q, uv=v, t=t, curl=.002)
@once
def crisps(b, key, w=.17, sheet="GROCER"):
    q, v, a = lab(sheet, key); h = w / a; f = lambda x, e: (max(0, 1 - abs(2 * x - 1) ** 2.6) ** .6) * (max(0, 1 - abs(2 * e - 1) ** 4) ** .6)
    for s in (-1, 1): b.sheet(lambda x, e: ((x - .5) * w * -s, s * (.034 * f(x, e) + .001 + .0025 * math.sin(e * 31 + x * 9) * f(x, e)), e * h), 14, 16, q, v if s < 0 else (v[2], v[1], v[0], v[3]))
def pcard(b, sheet, key, loc, rot=0, w=.12):
    """price card on a little wire stand or clipped"""
    with b.at(loc, rot): picture(b, sheet, key, w=w, loc=(0, 0, .005 + w * .33), rot=(-9, 0, 0), t=.002); b.box((w * .3, .02, .008), (0, .004, .004), m("iron"), b=.001)
def ropecoil(b, loc, r=.16, t=.009, n=7, mat="rope", rot=0, hang=True):
    """hank of rope over a hook (loc = the hook), or a flat coil on the floor"""
    R_ = random.Random(hash((round(loc[0], 2), n)) & 999)
    with b.at(loc, rot):
        for k in range(n):
            q = r * R_.uniform(.88, 1.08); o = R_.uniform(-.03, .03); pts = [(q * .62 * math.sin(a) + R_.uniform(-.004, .004), -.025 - .012 * (k % 3) + .008 * math.sin(a * 2 + k), -q * 1.25 * (1 - math.cos(a)) + o * (1 - math.cos(a)) / 2) for a in np.linspace(0, 2 * math.pi, 25)[:-1]] if hang else [(q * math.cos(a), q * math.sin(a), t + (k // 3) * t * 1.7 + R_.uniform(0, .002)) for a in np.linspace(0, 2 * math.pi, 33)[:-1]]
            if not hang: q = r - (k % 3) * t * 2; pts = [(q * math.cos(a), q * math.sin(a), t + (k // 3) * t * 1.8) for a in np.linspace(0, 2 * math.pi, 33)[:-1]]
            b.tube(pts, t, m(mat), seg=8, closed=True)
        if hang: [b.tube([(.03 * math.cos(a) * 1.2, -.035 + .05 * math.sin(a), -r * .55 + i * .012) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], t * .9, m(mat), seg=7, closed=True) for i in range(4)]
