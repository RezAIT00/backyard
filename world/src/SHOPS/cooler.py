# part of store.py: glass door coolers along the partition (v 9.42 .. 10.2), chest freezer at the right wall
CGL = uemat.glass("SH_coolglass", rough=.02); CGL["own"] = json.dumps(dict(num=dict(dirt=1.3), tex=dict(dirt_tex=TEX + "coolglass.png")))
b = B(); gl = B(); CW_, CD_, CHH = 1.50, .74, 2.06; CU0 = 3.02; WHT = sm("enam", "#e6e6e0", rough_mul=.65); FR = sm("frame", "#2a2c2e", "polished", rough_add=.24); LED = uemat.glow("SH_g_cool", (.90, .96, 1.), 2.2); HND = sm("handle", "#b4b6b8", "polished", rough_add=.16)
CG = [["soda_cola*5 soda_lemon*4 soda_orange*4", "soda_root*4 soda_grape*4 soda_cola*5", "sod_cola*8 sod_lemon*6 sod_orange*5", "sport_b*5 sport_r*5 water*6", "water*10 sport_b*4"], ["milk_w*4 milk_2*4", "milk_2*4 milk_1*4", "oj_carton*5 choc_carton*5 cream*4", "juice_o*5 juice_a*5", "cream*6 oj_carton*6"], ["butter*5 cheese_c*4", "yog_s*4 yog_p*4 yog_v*4 yog_b*4", "cheese_m*4 cheese_c*3 butter*3", "yog_b*5 yog_s*5 cream*4", "choc_carton*6 oj_carton*6"], ["sod_root*8 sod_grape*6 sod_cola*6", "sod_cola*9 sod_orange*8", "juice_a*5 juice_o*5", "sport_b*6 sport_r*5 water*4", "sport_r*6 water*6"]]
for i in range(4):
    uc = CU0 + (i + .5) * (CW_ + .008); X = mat4((uc, PV - .02, 0), 0); kc = r.uniform(.78, 1.)
    with b.at((uc, PV - .02, 0), 0):
        b.box((CW_ - .012, .04, CHH - .01), (0, -.0205, CHH / 2 - .005), WHT, b=.003, col=(.8,) * 3); [b.box((.045, CD_, CHH), (s * (CW_ / 2 - .0225), -CD_ / 2, CHH / 2), WHT, b=.005, col=(kc,) * 3) for s in (-1, 1)]; b.box((CW_ + .003, CD_ + .003, .09), (0, -CD_ / 2, CHH - .0435), WHT, b=.005); b.box((CW_ - .02, CD_ - .06, .20), (0, -CD_ / 2 + .03, .10), FR, b=.004); [b.box((CW_ - .16, .004, .008), (0, -CD_ + .0590, .04 + j * .019), DARK, b=.001) for j in range(7)]; b.box((CW_ - .08, CD_ - .06, .015), (0, -CD_ / 2, .215), WHT, b=.002)
        b.box((CW_ - .004, .05, .26), (0, -CD_ + .015, CHH + .125), sm("head", "#e6e6e0") if i % 2 else FR, b=.006, col=(.9,) * 3); [(b.box((.013, .010, CHH - .42), (s * (CW_ / 2 - .058) if s else 0, -CD_ + .083, .27 + (CHH - .42) / 2), LED, b=.003), b.box((.024, .010, CHH - .40), (s * (CW_ / 2 - .058) if s else 0, -CD_ + .0895, .27 + (CHH - .42) / 2), WHT, b=.002, col=(.5,) * 3)) for s in (-1, 0, 1)]; [b.box((.012, .010, .020), (s * (CW_ / 2 - .048), -CD_ + .085, zz), DARK, b=.001) for s in (-1, 1) for zz in (.30, 1.0, CHH - .19)]; b.box((.030, .062, CHH - .30), (0, -CD_ + .0465, .225 + (CHH - .30) / 2), WHT, b=.003, col=(.8,) * 3)      # tubes sit in clips on the side walls, the middle one on the door post
        ZC = [.226, .60, .97, 1.32, 1.65]
        for z in ZC[1:]: [b.tube([(x, -.038, z), (x, -CD_ + .13, z)], .0022, m("chrome"), seg=5) for x in np.arange(-CW_ / 2 + .06, CW_ / 2 - .05, .055)]; b.tube([(-CW_ / 2 + .043, -CD_ + .13, z - .0045), (CW_ / 2 - .043, -CD_ + .13, z - .0045)], .0045, m("chrome"), seg=6)
        for s in (-1, 1):
            x = s * (CW_ / 4 - .004); dw = CW_ / 2 - .010; z0, z1 = .235, CHH - .06; h = z1 - z0; op = 0
            [b.box((.038, .040, h), (x + t * (dw / 2 - .019), -CD_ - .004, z0 + h / 2), FR, b=.005, col=(.9,) * 3, edge=1.0, grain="z") for t in (-1, 1)]; [b.box((dw, .040, .045), (x, -CD_ - .004, z), FR, b=.005, col=(.9,) * 3) for z in (z0 + .0225, z1 - .0225)]; xh = x - s * (dw / 2 - .02); b.tube([(xh, -CD_ - .066, .93), (xh, -CD_ - .066, 1.415)], .0105, HND, seg=24); [b.tube([(xh, -CD_ - .022, zh), (xh, -CD_ - .066, zh)], .0065, HND, seg=16) for zh in (.985, 1.36)]; [b.lathe([(0, 0), (.0125, 0), (.0125, .003), (.011, .004), (0, .004)], HND, loc=(xh, -CD_ - .0238, zh), rot=(90, 0, 0), seg=24) for zh in (.985, 1.36)]; gl.T = [np.eye(4)]; 
            c_ = (0, 1, 2, 3, 1, 0, 3, 2)[2 * i + (s > 0)] / 4; uv = (c_ + .002, .002, c_ + .248, .998); uv = uv if s < 0 else (uv[2], uv[1], uv[0], uv[3])      # hands at the handle: every door its own marks
            with gl.at((uc, PV - .02, 0), 0): gl.card(dw - .07, h - .08, (x, -CD_ - .007, z0 + h / 2), CGL, uv=uv, t=.006)
        if i == 2: tag(b, "n_sticky", (.42, -CD_ - .0078, 1.52), (0, -4, 0), curl=.008)
        if i == 1: tag(b, "w3", (-.37, -CD_ - .014, .62), (0, 1, 0), w=.44, curl=.004) if False else None
    for j, z in enumerate(ZC):
        up = (ZC[j + 1] if j < 4 else CHH - .10) - z - .02; ks = P_(CG[i][j]); tk_ = fill(X @ mat4((0, -.05, 0)), ks, CW_ - .12, z + (.0025 if j else -.0005), up, CD_ - .20, None, .95 if j else .9, 5)
        if j:
            SUP.append([tuple(X @ Vector(p)) for p in ((-CW_ / 2 + .05, -CD_ + .125, z + .0022), (CW_ / 2 - .05, -CD_ + .125, z + .0022), (CW_ / 2 - .05, -.04, z + .0022), (-CW_ / 2 + .05, -.04, z + .0022))])
            with b.at((uc, PV - .02, 0), 0): [ticket(b, k, (x + r.gauss(0, .01), -CD_ + .1235, z - .012), (-6, r.gauss(0, 1.5), 0)) for x, k in tk_ if r.random() > .06]
    S.lamp((uc, PV - .02 - CD_ + .06, 1.18), 3200, 5600, 1.15, type="rect", dir=[round(q, 4) for q in S.W.to_3x3() @ Vector((0, 1, 0))], size=[1.2, 1.5], side=[round(q, 4) for q in S.W.to_3x3() @ Vector((1, 0, 0))], boost=float(os.environ.get("BOOST", 1.7)))
with b.at((CU0 + 2 * (CW_ + .008), PV - .02, 0), 0): tag(b, "s_dairy", (0, -CD_ - .013, CHH + .125), (0, 0, 0), w=1.44, t=.004)
soil(b, .22, 0, foot=.5); S.add(b, "GROCER_coolers"); S.add(gl, "GROCER_cooler_glass", ue_shadow=0); stand(CU0 - .01, PV - .02 - CD_ - .03, CU0 + 4 * (CW_ + .008), PV, 2.35)
# goods stored on top of the coolers
b = B(); x = CU0 + .25
while x < CU0 + 6.0 - .3: w = r.uniform(.30, .52); h = r.uniform(.20, .34); w, _, h = carton(w, .36, h, (x + w / 2, PV - .30 + r.gauss(0, .02), CHH + .0005), r.gauss(0, 3), .5); (carton(w * .95, .34, .24, (x + w / 2, PV - .30, CHH + .0015 + h), r.gauss(0, 5), .5) if r.random() < .75 else None); x += w + r.uniform(.01, .10)
# (all scans, nothing modelled left up there)
# chest freezer with sliding glass lids
b = B(); gl = B(); FU, FV, FL_, FD_ = u1 - .02, 6.75, 1.75, .70
with b.at((FU, FV, 0), -90):
    b.box((FL_, FD_ - .02, .70), (0, -FD_ / 2, .41), WHT, b=.012, col=(.92,) * 3); b.box((FL_ - .06, FD_ - .08, .07), (0, -FD_ / 2, .035), DARK, b=.002); [b.box((FL_ + .01, .045, .10), (0, y, .80), FR, b=.012, col=(1.3,) * 3) for y in (-.022, -FD_ + .012)]; [b.box((.045, FD_ - .070, .097), (s * (FL_ / 2 - .018), -FD_ / 2, .7985), FR, b=.012, col=(1.3,) * 3) for s in (-1, 1)]; b.box((FL_ - .1, FD_ - .1, .004), (0, -FD_ / 2, .763), sm("frost", "#eef2f4"), b=.001) if False else None; b.box((.03, FD_ - .05, .018), (0, -FD_ / 2, .858), m("alu"), b=.003); tag(b, "poster0", (-.45, -FD_ + .0083, .42), (0, .5, 0), w=.36, curl=.003)
    b.box((FL_ - .09, FD_ - .09, .01), (0, -FD_ / 2, .7655), m("plastic_white"), b=.002, col=(.95, 1, 1))
with gl.at((FU, FV, 0), -90): [gl.card(FL_ / 2 - .02, FD_ - .08, (s * (FL_ / 4 - .005), -FD_ / 2, .855 + (.010 if s > 0 else 0)), CGL, rot=(-90, 0, 0), uv=(.252 + .25 * (s > 0), .30, .498 + .25 * (s > 0), .72), t=.006) for s in (-1, 1)]
X = mat4((FU, FV, 0), -90); x = -FL_ / 2 + .20
for k, n in (("pizza", 2), ("pops", 3), ("peas_fz", 3)):
    for i in range(n):
        w, d, h = size(k)
        if x + w / 2 > FL_ / 2 - .075: break
        for q in range(2): S.obj(pk(k, i + q)[0], X=X @ mat4((x + r.gauss(0, .01), -.20 - q * .28 + r.gauss(0, .02), .772 + .0 * q), (0, 0, r.gauss(0, 6))) @ mat4((0, -h / 2, d / 2), (-90 + r.gauss(0, 3), 0, 0)), ue_col=0)
        x += w * 1.01
soil(b, .2, 0, foot=.45); S.add(b, "GROCER_freezer"); S.add(gl, "GROCER_freezer_glass", ue_shadow=0); stand(FU - FD_ - .01, FV - FL_ / 2 - .02, u1, FV + FL_ / 2 + .02, .87)
