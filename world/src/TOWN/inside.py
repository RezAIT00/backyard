"""What one sees through the windows of shops that stay shut: a dim room six metres deep, shelves, counter, lamps, and a display on the window floor"""
from facade import *
def shop(m, b, bm, S, P):
    rg = R(b, 77); W = b.W; xa, xb = P[0][3] - .12, P[-1][1] + .12; H = S["top"] + .28; D = 6.5; wc = np.array([(.52, .47, .38), (.38, .44, .40), (.60, .56, .47), (.45, .33, .26), (.30, .36, .42)][int(rg.integers(5))]); f = lambda P_: wc * (1 - .25 * fb(P_, 1.1, 3))[:, None]
    m.quad((xa, .10, 0), (xb, .10, 0), (xb, D, 0), (xa, D, 0), ["floor", "checker", "planks"][int(rg.integers(3))], (.8, .8, .8)); m.quad((xa, D, H), (xb, D, H), (xb, .02, H), (xa, .02, H), "plaster", (.72, .70, .63)); m.quad((xa, D, 0), (xb, D, 0), (xb, D, H), (xa, D, H), "plaster", col=f, n=(6, 4)); m.quad((xa, .02, 0), (xa, D, 0), (xa, D, H), (xa, .02, H), "plaster", col=f, n=(6, 4)); m.quad((xb, D, 0), (xb, .02, 0), (xb, .02, H), (xb, D, H), "plaster", col=f, n=(6, 4)); m.quad((xa, .06, S["top"]), (xb, .06, S["top"]), (xb, .06, H), (xa, .06, H), "plaster", wc)
    n = 2 if xb - xa < 8 else 3
    for i in range(n):
        for y in (2.2, 4.6): x = xa + (xb - xa) * (i + .5) / n; m.tube([(x, y, H), (x, y, H - .55)], .008, "brass", (.5, .4, .25), n=6); m.lathe([(.15 * math.sin(a), H - .70 - .15 * math.cos(a)) for a in np.linspace(.0006, 2.75, 18)], *GLOBE, n=40, at=(x, y, 0), cap=False); m.lathe([(.064, H - .575), (.060, H - .553), (.012, H - .545)], "brass", (.4, .32, .2), n=20, at=(x, y, 0), cap=False)
        lamp(m, xa + (xb - xa) * (i + .5) / n, 2.6, H - 1.0, 1500, 2900, 6., mw=bm)
    for s, x in ((1, xa), (-1, xb)) if b.k["trade"] not in ("laundry", "hotel", "vacant") else ():                                             # wall shelves with goods
        for y0 in (1.9, 3.3, 4.7): shelf(m, x, y0, s, rg)
    import display as W_; W_.furnish(b.k["trade"], m, bm, xa, xb, D, H, rg)
    if b.k["trade"] not in W_.RM: m.box(xa + 1.2, xb - 1.2, D - 1.7, D - 1.1, 0, .95, "mahog", (.8, .75, .7), b=.01); m.box(xa + 1.15, xb - 1.15, D - 1.75, D - 1.05, .95, .99, "oak", (.7, .6, .5), b=.008)
    n = 0
    for k, u0, v0, u1, v1 in P:
        if k == "glass" and abs(v0 - v1) < .01 and u1 - u0 > .8: deck(m, b, bm, S, u0, u1, rg, n); n += 1
def shelf(m, x, y0, s, rg, w=1.3, h=2.3, d=.34):
    X = lambda a: x + s * a; bx = lambda a, b_, y, y2, z, z2, mt, c, bv=.004: m.box(min(X(a), X(b_)), max(X(a), X(b_)), y, y2, z, z2, mt, c, b=bv); wd = ("oak", (.75, .65, .55)) if rg.random() < .5 else ("wood", np.array((.60, .56, .46)))
    bx(.0, .02, y0, y0 + w, 0, h, *wd); [bx(0, d, y, y + .025, 0, h, *wd) for y in (y0, y0 + w - .025)]
    for z in (.10, .55, .98, 1.40, 1.82, h):
        bx(0, d, y0, y0 + w, z - .022, z, *wd)
        if z < h:
            y = y0 + .05
            while y < y0 + w - .16: ww, hh, dd = rg.uniform(.05, .24), rg.uniform(.10, .34), rg.uniform(.12, .28); c = rg.choice([(.45, .10, .06), (.08, .16, .26), (.55, .45, .25), (.62, .58, .48), (.10, .22, .14), (.42, .25, .12), (.70, .66, .58)], axis=0) * rg.uniform(.6, 1.2); bx(.04, .04 + dd, y, y + ww - .012, z, z + hh, "matte" if rg.random() < .6 else "satin", np.clip(c, 0, 1), .003); y += ww * rg.uniform(1., 1.3)
def deck(m, b, bm, S, u0, u1, rg, n, y0=.17, y1=1.30):
    z = S["riser"]; m.box(u0, u1, y0, y1, z - .04, z, "oak", (.8, .7, .6), b=.004); m.box(u0, u1, y1 - .03, y1, 0, z + (.05 if b.k["trade"] in ("hotel", "barber", "laundry", "tavern", "radio") else .55), "wood", np.clip(np.array(S["c"]) * .9 + .06 + .16 * (max(S["c"]) < .1), 0, .5), b=.004)
    if b.k["trade"] not in ("hotel", "barber", "laundry", "tavern", "radio"):          # the low wall behind the show is joinery: cap, rails, stiles
        cw = np.clip(np.array(S["c"]) * .9 + .06 + .16 * (max(S["c"]) < .1), 0, .5) * .94; zt = z + .55; m.box(u0 - .01, u1 + .01, y1 - .055, y1 + .02, zt, zt + .024, "oak", (.55, .42, .30), b=.005); nq = max(2, int(round((u1 - u0) / .62)))
        for ys, ye in ((y1 - .042, y1 - .030), (y1, y1 + .012)): m.box(u0, u1, ys, ye, zt - .075, zt - .001, "wood", cw, b=.003); m.box(u0, u1, ys, ye, z + .002, z + .085, "wood", cw, b=.003); [m.box(u0 + (u1 - u0 - .06) * i / nq, u0 + (u1 - u0 - .06) * i / nq + .06, ys, ye, z + .087, zt - .077, "wood", cw * RG(i).uniform(.93, 1.05), b=.003) for i in range(nq + 1)]
    lamp_strip(m, u0 + .2, u1 - .2, .30, S["top"] - .06)
    import display as W_; f = W_.W.get(b.k["trade"])
    if f: d = W_.D(m, bm, u0, u1, z, S["top"], rg, n, b); f(d)
GLOBE = ("satin", (.80, .77, .69))          # opal glass by day, not lit: a lit one is a flat disc
def lamp_strip(m, x0, x1, y, z): [m.tube([(x0 + (x1 - x0) * q, y, z + .03), (x0 + (x1 - x0) * q, y, z + .22)], .005, "metal", (.5, .5, .48), n=6) for q in (.18, .82)]; m.box(x0, x1, y - .04, y + .04, z, z + .04, "metal", (.7, .7, .68)); m.tube([(x0 + .03, y, z - .012), (x1 - .03, y, z - .012)], .013, "emitwarm", n=8)
