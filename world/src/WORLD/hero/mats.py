"""mats.py: the three surfaces of the hero patches as functions of a backend (xmat.py): road, walk, kerb. Maps: world/hero/PATCH_{u1,u2,n}.png (paint.py says what each channel is), scans: world/hero/tex/scans.json
Colours are true albedos, linear. A distance d from the maps is sharpened with the height of the scan's own stones, so every edge breaks along the grain"""
import json, os
HERO = "C:/Backyard/world/hero/"; J = json.load(open(HERO + "tex/scans.json")); SZ = {k: v.get("size", 1.) for k, v in J.items()}
def files(patch):
    """map name -> file, for both programs"""
    o = {f"{a}_{k}": v[a] for k, v in J.items() for a in ("b", "n", "orm") if a in v}; o.update(u1=f"{HERO}{patch}_u1.png", u2=f"{HERO}{patch}_u2.png", n_patch=f"{HERO}{patch}_n.png"); return o
def scan(B, k, rot=0, off=(0, 0), size=None):
    """colour with mean 1, masks, normal"""
    m = J[k]["mean"]; s = size or SZ[k]; c = B.tex(k, s, rot, off); return c / B.v3(*m), B.orm(k, s, rot, off), B.nrm(k, s, rot, off)
def base(B):
    n1, n2 = B.orm("noise", 7.3), B.orm("noise", 1.9, 1, (.31, .77)); return B.uniq("u1"), B.uniq("u2"), n1, n2
def grit(B, m, h, n2): return B.sstep(.30, .62, m + (h - .5) * .42 + (n2.b - .5) * .55)
def road(B, home=False):
    U, V, n1, n2 = base(B); L = B.lerp; ss = B.sstep; dirt, pol, oil, tone = V.r, V.g, V.b, V.a
    a, ao, an = scan(B, "a31", 0, (0, 0), 1.7); b, bo, bn = scan(B, "a23", 1, (.3, .1), 1.4); c, co, cn = scan(B, "a20", 3, (.1, .6)); y, yo, yn = scan(B, "a15", 0, (.2, .4), 1.7); g, go, gn = scan(B, "c49", 2, (.5, .2), .9)
    k = ss(.38, .62, n1.r + (n2.g - .5) * .5); k2 = ss(.42, .66, n1.g + (n2.r - .5) * .4) * .55; col = L(L(a, b, k), c, k2); h = L(L(ao.b, bo.b, k), co.b, k2); rgh = L(L(ao.g, bo.g, k), co.g, k2); sh = L(L(ao.r, bo.r, k), co.r, k2); n = B.mixn(B.mixn(an, bn, k), cn, k2)
    x, xo, xn = scan(B, "gem", 1, (.35, .65), 1.15); xl = B.pw(B.lum(x), 1.55); ex = ss(.30, .66, .34 + .30 * pol + (n1.r - .5) * .7 + (n2.g - .5) * .45 + (xo.b - .5) * .20); col = L(B.pw(col, 1.35), (x * .35 + B.lum(x) * .65) * (.50 + .50 * xl), ex); h = L(h, xo.b, ex); rgh = L(rgh, xo.g * .35 + .55, ex); sh = L(sh, xo.r * .7 + .3, ex); n = B.mixn(n, (xn[0] * .85, xn[1] * .85, xn[2]), ex)
    dead = B.v3(.126, .122, .114) if home else B.v3(.112, .110, .105)
    old = col * dead * L(.62, 1.40, tone) * L(.86, 1.14, n1.b) * (1. + .20 * pol * h); old = old * L(1., .30, oil * L(.75, 1.15, 1. - h))
    # young tarmac, still black, stones bedded in; tar band, crack
    ny = ss(-.0015, .0025, U.a * .05 - .025 + (yo.b - .5) * .007); young = y * B.v3(.043, .043, .044) * L(.75, 1.3, n2.r) * L(1., .55, oil); old = L(old, young, ny); rgh = L(rgh, yo.g * 1.05, ny); n = B.mixn(n, yn, ny); h = L(h, yo.b, ny); sh = L(sh, yo.r, ny)
    sd = U.r * .05 - .010 + (h - .5) * .0026 + (n2.b - .5) * .0020; ck = 1. - ss(-.0010, .0014, sd); lip = 1. - ss(.0, .016, sd); old = old * L(1., .74, lip)
    # paint sits on the stones, goes first where tyres run, lies longest in the pits
    pd = U.g * .05 - .025; pm = ss(-.0012, .0012, pd + (h - .5) * .006) * ss(.24, .50, (1. - h) * .42 + n2.b * .30 + n2.g * .28 + B.mn(pd * 9., .16) - pol * .10); across = B.pos.g; yel = (1. - ss(.20, .24, abs_(B, across - 11.))) if not home else 0.
    pc = L(B.v3(.50, .485, .43), B.v3(.40, .262, .058), yel) if not home else B.v3(.05, .11, .26); pc = pc * L(.72, 1.06, n1.b) * L(.80, 1.08, n2.b); old = L(old, pc, pm * .93); rgh = L(rgh, .62, pm * .8)
    td = U.b * .05 - .025; tm = ss(-.0010, .0012, td + (h - .5) * .003 + (n2.b - .5) * .004); tc = B.v3(.0125, .0125, .0135) * L(.8, 1.9, n2.g) ; tdust = ss(.48, .80, n2.b * .6 + n1.b * .45); old = L(old, L(tc, B.v3(.060, .056, .050), tdust * .30), tm); rgh = L(rgh, L(.54, .80, tdust), tm); n = B.mixn(n, (n[0] * .22, n[1] * .22, n[2]), tm)
    # grit washed to the side, dust in the cracks
    gm = grit(B, dirt, go.b, n2); gc = (g * .55 + B.lum(g) * .45) * B.v3(.128, .113, .092) * L(.70, 1.18, n1.b); film = ss(.10, .85, dirt) * .55; old = L(old, old * .55 + B.v3(.046, .037, .027), film); old = L(old, gc, gm); rgh = L(rgh, .93, B.mx(gm, film)); n = B.mixn(n, (gn[0] * 1.25, gn[1] * 1.25, gn[2]), gm)
    ms = (1. - ss(.0002, .0060, U.r * .05 - .010 + (n2.b - .5) * .014 + (1. - n2.g) * .007 + (h - .5) * .006)) * ss(.50, .62, n1.g + (n2.r - .5) * .25) * (1. - pol * .8) * (1. - ny); mc = L(B.v3(.052, .042, .030), B.v3(.040, .047, .020), ss(.45, .6, n2.r)) * L(.45, 1.5, n2.b)
    old = L(old, B.v3(.016, .0135, .010) + B.v3(.045, .036, .024) * ss(.45, .7, n2.g), ck * (1. - .55 * gm)); old = L(old, mc, ms * .9); rgh = L(rgh, .95, B.mx(ck, ms)); rgh = rgh - .10 * pol * (1. - gm) - .16 * oil; N = B.nrm("patch", 0); k = 1.25 - .35 * pol
    return dict(base=old, rough=B.mn(B.mx(rgh * 1.02, .28), .97), ao=sh * (1. - .65 * ck), n=(n[0] * k + N[0], n[1] * k + N[1], n[2]), spec=.42)
def abs_(B, x): return B.mx(x, x * -1.)
def concrete(B, kerb=False, home=False):
    """aged concrete: broomed skin, worn through to sand and stones, weather-black in blotches, dirt in the joints"""
    U, V, n1, n2 = base(B); L = B.lerp; ss = B.sstep; dirt, wear, stain, tone = V.r, V.g, V.b, V.a
    a, ao, an = scan(B, "gran", 1, (.2, .3), 1.7); b, bo, bn = scan(B, "g04", 0, (.6, .1), 1.55); w, wo, wn = scan(B, "gem", 2, (.15, .45), 1.05); d, do, dn = scan(B, "cr2", 3, (.4, .4), 1.9); g, go, gn = scan(B, "c49", 1, (.5, .7), .9)
    k = ss(.36, .64, n1.r + (n2.g - .5) * .3); skin = L(a, b, k) * .75 + .25; so = L(ao, bo, k); sn = B.mixn(an, bn, k); wm = ss(.36, .74, wear + (n2.b - .5) * .35 + (wo.b - .5) * .42)
    tint = B.v3(.246, .240, .220) if not home else B.v3(.240, .234, .213); ww = L(w, g, .30 if not kerb else .55); col = L(skin * tint, (ww * .8 + .2) * B.v3(.224, .212, .188), wm) * L(.60, 1.42, tone) * L(.84, 1.15, n1.b) * L(.90, 1.08, n2.r); rgh = L(so.g * .85 + .18, wo.g * .5 + .48, wm); h = L(so.b, wo.b, wm); sh = L(so.r * .5 + .5, wo.r * .8 + .2, wm); n = B.mixn(sn, (wn[0] * .9, wn[1] * .9, wn[2]), wm)
    if not kerb: br, bh = B.nrm("broom", 1.0, 0, (.2, .1)), B.orm("broom", 1.0, 0, (.2, .1)); bm = (1. - wm) * (1. - U.a) * L(.35, 1., n1.g); n = B.addn(n, br, bm * .85); col = col * L(1., bh.b * .36 + .82, bm)
    # rain and soot: dark skin in blotches, brown prints of leaves and iron
    bl = ss(.20, .80, stain + (do.b - .5) * .25 + (n2.b - .5) * .35); col = col * L(B.v3(1., 1., 1.), (d * .4 + B.lum(d) * .6) * B.v3(.56, .55, .52), bl * .75); 
    if not kerb: col = col * L(B.v3(1., 1., 1.), B.v3(.70, .55, .38), ss(.12, .85, U.b + (n2.b - .5) * .30) * .42)
    sd = U.r * .05 - .010 + (h - .5) * .003 + (n2.b - .5) * .0025; ck = 1. - ss(-.0008, .0010, sd); lip = 1. - ss(.0, .010, sd); col = col * L(1., .80, lip)
    if not kerb: gd = U.g * .02 - .010 + (n2.b - .5) * .0035; gm = ss(-.0006, .0006, gd); col = L(col, L(B.v3(.027, .026, .025), B.v3(.105, .100, .092), ss(.46, .66, n1.g + (n2.r - .5) * .7)) * L(.7, 1.5, n2.g), gm * .94); rgh = L(rgh, .66, gm); n = B.mixn(n, (n[0] * .4, n[1] * .4, n[2]), gm)
    else:
        ch = ss(-.0008, .0010, U.g * .02 - .010 + (go.b - .5) * .003); col = L(col, g * B.v3(.255, .215, .168), ch); n = B.mixn(n, (gn[0] * 1.5, gn[1] * 1.5, gn[2]), ch); rgh = L(rgh, .9, ch)
        sc = ss(.10, .75, U.b + (n2.b - .5) * .45 + (h - .5) * .25); ru = ss(.64, .78, n1.b); col = L(col, L(B.v3(.034, .033, .032), B.v3(.125, .072, .040) * L(.6, 1.3, n2.b), ru), sc * L(.72, .30, ru)); rgh = L(rgh, .70, sc)
    if kerb:
        q = abs_(B, B.pos.g - 11.) - 9.9; ym = B.vc.r * ss(.418, .432, q + (n2.b - .5) * .006) * (1. - ss(.622, .632, q)) * (1. - ch) * ss(.36, .58, n2.b * .42 + (1. - h) * .28 + n2.g * .25 + n1.b * .15 - ss(.505, .535, q) * .10); yc = B.v3(.46, .275, .034) * L(.62, 1.08, n1.b) * L(.8, 1.1, n2.r); col = L(col, L(yc, col, sc * .8 * (1. - ru) + bl * .25), ym * .92); rgh = L(rgh, .66, ym)
    gm = grit(B, dirt, go.b, n2) * (.90 if kerb else .72); film = ss(.05, .80, dirt + (n2.g - .5) * .25) * .62; col = L(col, col * .50 + B.v3(.040, .033, .024), film); col = L(col, (g * .55 + B.lum(g) * .45) * B.v3(.112, .098, .078) * L(.65, 1.2, n2.g), gm); rgh = L(rgh, .93, gm); n = B.mixn(n, gn, gm)
    if not kerb: jm = ss(.60, .92, dirt + (n2.b - .5) * .42 + (n2.r - .5) * .30 + (h - .5) * .25); jc = L(B.v3(.074, .062, .047), B.v3(.040, .048, .022), ss(.54, .74, n1.g + (n2.r - .5) * .75)) * L(.60, 1.40, n2.b) * L(.8, 1.2, n2.g); jc = jc * (B.pw(B.lum(g), 1.4) * 1.05 + .18) + B.v3(.150, .138, .118) * (ss(.60, .80, go.b) * ss(.45, .70, n2.r) * .55); col = L(col, jc, jm * .92); rgh = L(rgh, .95, jm); n = B.mixn(n, (gn[0] * 1.5, gn[1] * 1.5, gn[2]), jm)      # soil and moss in the joints
    if kerb: mo = ss(.28, .60, U.a + (n2.b - .5) * .55); col = L(col, B.v3(.034, .047, .014) * L(.55, 1.6, n2.b), mo * .85); rgh = L(rgh, .96, mo)
    col = L(col, L(B.v3(.018, .015, .011), B.v3(.082, .068, .050) * L(.6, 1.35, n2.b), ss(.44, .60, n1.g + (n2.r - .5) * .6) * .85), ck); N = B.nrm("patch", 0); return dict(base=col, rough=B.mn(B.mx(rgh, .40), .97), ao=sh * (1. - .6 * ck), n=(n[0] * 1.05 + N[0], n[1] * 1.05 + N[1], n[2]), spec=.40)
ALL = dict(HS_road=lambda B: road(B), HS_walk=lambda B: concrete(B), HS_kerb=lambda B: concrete(B, True), HH_road=lambda B: road(B, True), HH_walk=lambda B: concrete(B, False, True), HH_kerb=lambda B: concrete(B, True, True))
def master(k):
    """name of the Unreal master: changes with its code, because an open game keeps the old file locked"""
    import xmat, zlib; B = xmat.HL(); o = ALL[k](B); return f"M_{k}_{zlib.crc32((repr(sorted(B.T.items(), key=str)) + ''.join(str(B.finish(v)) for v in o.values() if not xmat.num(v)) + str(o['spec']) + 'uv from nodes, whole maps clamped').encode()) & 0xffffff:06x}"
if __name__ == "__main__":
    import xmat
    for k, f in ALL.items(): B = xmat.HL(); o = f(B); print(k, "maps", len(B.T), "lines", len(B.L), {c: len(B.finish(v)) for c, v in o.items() if not xmat.num(v)})
