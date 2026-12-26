"""Second set of drawn sheets for the grocer.  python art_store.py [ticks] [shelf] [wall]
TICK: one shelf ticket per product, with its own name and price -> tex/TICK_base/_orm.png + TICK.json {key: [u0,v0,u1,v1]} (58 x 30 mm)
SHELF: worn enamel shelf boards, four strips of 1.22 x .42 m, front edge at the bottom -> tex/SHELF_base/_orm/_n.png
BOARD: painted narrow wall boards, twelve different, 3.65 m high -> tex/BOARD_*.png"""
from pk import *; import sys, time, zlib
PK = json.load(open(TEX + "PAKS.json")); PRICE = dict(tp12=8.99, charcoal=6.99, rusty_dry=11.49, dew_powder=7.49, mor_can=9.99, mor_dark=9.99, cof_bag=8.49, cof_bag2=8.49)
def save(n, base, ro, h=None, k=1.6):
    pic(np.clip(base, 0, 1)).save(f"{TEX}{n}_base.png", compress_level=1); o = np.zeros((*ro.shape, 3), np.float32); o[..., 0] = 1; o[..., 1] = np.clip(ro, .08, 1); pic(o).save(f"{TEX}{n}_orm.png", compress_level=1)
    if h is not None: gy, gx = np.gradient(h * k); q = np.dstack([-gx, gy, np.ones_like(gx)]); q /= np.linalg.norm(q, axis=2, keepdims=True); pic(q * .5 + .5).save(f"{TEX}{n}_n.png", compress_level=1)
def ticks():
    CW, CH = 184, 92; nx = 11; S = 2048; B = np.full((S, S, 3), 235, np.uint8); J = {}; PP = {}
    for i, k in enumerate(PK):
        r = random.Random(zlib.crc32(k.encode())); t = PK[k]["title"]; w_ = t.replace("�", "·").upper().split(); nm = " ".join(w_[-3:] if len(w_) > 3 else w_)[:22]; P = 2; W, H = CW * P, CH * P; im = Image.new("RGB", (W, H), C(r.choice(("#f7f6f1", "#f4f2ea", "#fbfaf6", "#f1ecda", "#f6f4ee")))); pr = PRICE.get(k) or r.choice([.59, .69, .79, .89, .99, 1.19, 1.29, 1.49, 1.79, 1.99, 2.29, 2.49, 2.79, 3.19, 3.49])
        if k[:3] in ("gum", "bar"): pr = r.choice((.35, .5, .75, .89))
        PP[k] = pr
        text(im, (W * .035, H * .13), nm, NF, None, (22, 22, 24), "lm", w=W * .90, h=H * .17); text(im, (W * .965, H * .54), f"{pr:.2f}".lstrip("0"), "ArchivoNarrow[wght].ttf@700", None, (15, 15, 17), "rm", w=W * .50, h=H * .46); barcode(im, (int(W * .03), int(H * .50), int(W * .43), int(H * .96)), i); text(im, (W * .965, H * .89), f"{pr / 15 * 100:.1f}¢ PER OZ", NR, None, (70, 70, 72), "rm", w=W * .34, h=H * .10); text(im, (W * .035, H * .36), f"{r.randint(10000, 99999)}-{r.randint(100, 999)}  {r.randint(1, 12):02d}/{r.randint(1, 28):02d}", NR, None, (95, 95, 95), "lm", w=W * .36, h=H * .10)
        a = arr(printed(im, i, .03)); n = fnoise(W, H, 4, 4, i); a = a * (1 - .10 * np.clip(n - .5, 0, 1)[..., None] * np.array([.6, .9, 1.5])); im = pic(a).resize((CW - 6, CH - 4), Image.LANCZOS); x, y = 3 + (i % nx) * CW, 3 + (i // nx) * CH
        if y + CH > S: raise SystemExit("ticket sheet full")
        q = np.pad(np.asarray(im), ((1, 1), (1, 1), (0, 0)), mode="edge"); B[y - 1:y - 1 + q.shape[0], x - 1:x - 1 + q.shape[1]] = q; J[k] = [x / S, 1 - (y + CH - 4) / S, (x + CW - 6) / S, 1 - y / S]
    Image.fromarray(B).save(TEX + "TICKS_base.png", compress_level=1); o = np.zeros((64, 64, 3), np.uint8); o[:] = (255, 96, 0); Image.fromarray(o).save(TEX + "TICKS_orm.png"); json.dump(J, open(TEX + "TICKS.json", "w")); json.dump(PP, open(TEX + "TICKP.json", "w")); print("tickets", len(J))
def lines_(w, h, n, f, rn, blur=.6):
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); [f(d) for _ in range(n)]; return np.asarray(im.filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255
def shelf():
    """enamel boards: dust film at the back, rubbed bright lanes where goods slide, rings of tins, sticky spill, glue of old labels, chips and rust at the lip"""
    N = 2048; h = 512; B, R_, Hh = [], [], []
    for s in range(4):
        rn = np.random.default_rng(s + 3); y, x = np.mgrid[0:h, 0:N].astype(np.float32); y /= h; n1 = fnoise(N, h, 9, 4, s); n2 = fnoise(N, h, 40, 4, s + 9); n3 = fnoise(N, h, 160, 3, s + 20); front = y      # row 511 = front
        c = np.array((.875, .855, .79), np.float32)[None, None] * (1 - .05 * (n1 - .5))[..., None]; ro = .42 + .12 * (n2 - .5)
        dust = np.clip(1.15 - front * 1.6 + (n1 - .5) * .9, 0, 1) * .55; c = c * (1 - dust[..., None] * np.array([.24, .26, .30])); ro += .32 * dust
        slide = lines_(N, h, 420, lambda d: (lambda X, Y, L, v, w: d.line((X, Y, X + rn.normal(0, 5), Y + L), fill=int(v), width=int(w)))(rn.uniform(0, N), rn.uniform(0, h), rn.exponential(90) + 20, rn.uniform(30, 150), rn.choice([1, 1, 2, 3])), rn, .7); c = c * (1 - .20 * slide[..., None] * np.array([.8, .9, 1.])); ro += .15 * slide
        rings = Image.new("L", (N, h), 0); d = ImageDraw.Draw(rings)
        for _ in range(34): X, Y, q = rn.uniform(0, N), rn.uniform(60, h), rn.choice([62, 62, 70, 85]); d.arc((X - q, Y - q * 1.38 / 1.68 * 1., X + q, Y + q * .82), rn.uniform(0, 360), rn.uniform(360, 700), fill=int(rn.uniform(40, 170)), width=int(rn.integers(2, 6)))
        rg = np.asarray(rings.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255 * np.clip(n2 * 2 - .4, 0, 1); c = c * (1 - .26 * rg[..., None] * np.array([.7, .9, 1.15])); ro += .15 * rg
        for _ in range(rn.integers(1, 4)): X, Y, q = rn.uniform(0, N), rn.uniform(120, h), rn.uniform(30, 110); m_ = np.clip(1.3 - np.hypot(x - X, (y * h - Y) * 1.2) / q + (n2 - .5) * 1.8, 0, 1); e = np.clip(m_ * 4, 0, 1) * (1 - .55 * np.clip(m_ * 2 - .4, 0, 1)); tc = np.array([(.55, .30, .12), (.45, .16, .10), (.62, .52, .30)][rn.integers(0, 3)]); c = c * (1 - .17 * e[..., None]) + tc * .17 * e[..., None]; ro = ro * (1 - e) + .24 * e
        grime = np.clip((front - .80) / .2, 0, 1) ** 1.5 * np.clip(n2 * 1.6 - .2, 0, 1); c = c * (1 - .20 * grime[..., None] * np.array([.8, .95, 1.1])); chip = np.clip((n3 * .6 + n2 * .6 - .80 - (1 - front) * 5.) * 14, 0, 1); c = c * (1 - chip[..., None]) + (np.array((.40, .27, .18)) * (.7 + .7 * n3[..., None])) * chip[..., None]; ro = ro * (1 - chip) + .8 * chip
        rubbed = np.clip(1 - np.abs(front - .965) / .02, 0, 1) * np.clip(n1 * 2.2 - .7, 0, 1); c = c * (1 - .5 * rubbed[..., None]) + np.array((.50, .50, .51)) * .5 * rubbed[..., None]; ro = ro * (1 - .4 * rubbed); hh = -1.2 * chip - .15 * slide + .5 * n2
        B.append(c); R_.append(ro); Hh.append(hh)
    save("SHELF", np.concatenate(B), np.concatenate(R_), np.concatenate(Hh), .9); q = pic(np.clip(np.concatenate(B), 0, 1)); q.save(ROOT + "/checks/SHOPS/shelf_look.jpg", quality=90)
def rails():
    """coloured price rails, eight strips of 1.22 m x 32 mm, five blue, three wine red: plastic rubbed dull, scratches from the ticket knife, glue and torn paper where old tickets were, dust on the upper lip, black finger dirt in the lower groove. And price gun stickers beside them -> tex/RAIL_*.png + RAIL.json"""
    N, h, n = 4096, 112, 8; T_ = 1024; B = np.ones((T_, N, 3), np.float32) * .5; R_ = np.full((T_, N), .4, np.float32); Hh = np.zeros((T_, N), np.float32)
    def scr(rn, k, long, amp, wid, blur):      # drawn three times as large, so thin lines stay smooth
        im = Image.new("L", (N * 3, h * 3), 0); d = ImageDraw.Draw(im)
        for _ in range(k):
            X, Y, L, a, v, w = rn.uniform(0, N * 3), rn.uniform(0, h * 3), (rn.exponential(long) + 10) * 3, (rn.normal(0, .22) if rn.random() < .8 else rn.normal(1.57, .25)), rn.uniform(*amp), rn.integers(*wid); bend = rn.normal(0, .10); P = [(X, Y)]
            for _ in range(6): P.append((P[-1][0] + L / 6 * math.cos(a), P[-1][1] + L / 6 * math.sin(a))); a += bend / 6
            d.line(P, fill=int(v), width=int(w))
        return np.asarray(im.resize((N, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255
    for s in range(n):
        rn = np.random.default_rng(s + 60); y, x = np.mgrid[0:h, 0:N].astype(np.float32); e = y / h; n1 = fnoise(N, h, 7, 4, s + 2); n2 = fnoise(N, h, 90, 5, s + 31); n3 = fnoise(N, h, 420, 3, s + 77); base = np.array((.150, .250, .455) if s < 5 else (.460, .140, .145), np.float32); fade = np.clip(n1 * 1.6 - .45, 0, 1)[..., None]
        c = np.ones((h, N, 3), np.float32) * base; c = c * (1 - .22 * fade) + np.array((.42, .46, .52) if s < 5 else (.52, .40, .38)) * .22 * fade; c = c * (1 + .05 * (n2 - .5) + .05 * (n3 - .5))[..., None]; ro = .32 + .20 * n1 + .08 * n2; hh = np.zeros((h, N), np.float32)
        haze = scr(rn, 900, 26, (30, 120), (1, 3), .5); sc = scr(rn, 60, 90, (110, 235), (2, 4), .35); c = c + (.72 - c) * (.10 * haze + .30 * sc)[..., None]; ro += .16 * haze + .16 * sc; hh -= .25 * haze + .9 * sc
        for _ in range(rn.integers(6, 11)):      # places of old tickets: the plastic under them kept its colour, a broken line of glue and dust along the edge, sometimes torn paper left
            w = rn.uniform(150, 196); X = rn.uniform(0, N - w); tl = rn.normal(0, .012); yy = y + (x - X) * tl; d_ = np.minimum(np.minimum(x - X, X + w - x), np.minimum(yy - 10, 104 - yy)); ins = np.clip(d_ / 3, 0, 1); wob = fnoise(N, h, 200, 3, int(X)); c = c * (1 - .10 * ins[..., None]) + base * .10 * ins[..., None]; g = np.clip(1 - np.abs(d_ + 2 * wob) / 1.7, 0, 1) * np.clip(wob * 3.4 - 1.35, 0, 1); c = c * (1 - .30 * g[..., None] * np.array([.8, .95, 1.1])); ro += .22 * g + .05 * ins
            if rn.random() < .26:
                side = (x - X) / w if rn.random() < .5 else 1 - (x - X) / w; f_ = fnoise(N, h, 60, 5, int(X) + 3, .62); m_ = np.clip((f_ - .30 - .75 * np.clip(side, 0, 1) + .10 * (wob - .5)) * 26, 0, 1) * np.clip(d_, 0, 1); t_ = np.clip((f_ - .36 - .75 * np.clip(side, 0, 1)) * 26, 0, 1) * np.clip(d_, 0, 1); p_ = np.array((.86, .84, .78)); c = c * (1 - .85 * m_[..., None]) + p_ * .85 * m_[..., None] * (.80 + .14 * t_ + .10 * n3)[..., None]; ro = ro * (1 - m_) + .85 * m_; hh += 1.2 * m_ + 1.4 * t_
        dust = np.clip(1 - e / .20, 0, 1) * np.clip(n1 * 1.6 + .3 * n3 - .1, 0, 1); c = c * (1 - .35 * dust[..., None]) + np.array((.46, .44, .40)) * .35 * dust[..., None]; ro += .35 * dust; low = np.clip((e - .74) / .26, 0, 1) ** 1.3 * np.clip(n2 * 1.8 - .1, 0, 1); c = c * (1 - .50 * low[..., None]); ro += .15 * low
        ed = np.minimum(e, 1 - e); cf = fnoise(N, h, 150, 5, s + 91, .6); lv = cf - .80 - .55 * np.clip(ed / .16, 0, 1); chip = np.clip(lv * 34, 0, 1); rim = np.clip(1 - np.abs(lv - .004) * 60, 0, 1) * (1 - chip); c = c * (1 - .30 * rim[..., None]); c = c * (1 - chip[..., None]) + np.array((.60, .585, .55)) * (.92 + .14 * n3)[..., None] * chip[..., None]; ro = ro * (1 - chip) + .5 * chip; hh -= 2.2 * chip
        B[s * h:(s + 1) * h] = c; R_[s * h:(s + 1) * h] = ro; Hh[s * h:(s + 1) * h] = hh
    J = dict(rail=[[0, 1 - (s + 1) * h / T_ + .002, 1, 1 - s * h / T_ - .002] for s in range(n)]); X = 8; J["gun"] = []
    for i, p in enumerate(("1.29", ".89", "2.49", ".59", "3.19", "1.79", ".99", "1.49", "2.29", ".79", "1.99", "3.49")):      # price gun: two lines, 22 x 12 mm, orange, white, yellow
        W, H = 176, 100; im = Image.new("RGB", (W * 2, H * 2), C(("#f4f1e8", "#f4f1e8", "#f08a3c", "#f6d84a")[i % 4])); text(im, (W, H * .37), "GREENGAGE", NB, None, (50, 40, 90), w=W * 1.67, h=H * .41); text(im, (W, H * 1.23), "$" + p, "IBMPlexMono-Medium.ttf", None, (60, 40, 110), w=W * 1.67, h=H * .97); a = arr(im.resize((W, H), Image.LANCZOS)); a = np.clip(a * (.94 + .1 * fnoise(W, H, 6, 3, i)[..., None]), 0, 1); y0 = T_ - H - 8; q = np.pad(a, ((4, 4), (4, 4), (0, 0)), mode="edge"); B[y0 - 4:y0 + H + 4, X - 4:X + W + 4] = q; R_[y0 - 4:y0 + H + 4, X - 4:X + W + 4] = .45; J["gun"].append([X / N, 1 - (y0 + H) / T_, (X + W) / N, 1 - y0 / T_]); X += W + 12
    save("RAIL", np.clip(B, 0, 1), R_, Hh, .5); json.dump(J, open(TEX + "RAIL.json", "w")); pic(np.clip(B, 0, 1)).save(ROOT + "/checks/SHOPS/rail_look.jpg", quality=92); print("rail ok")
def board():
    """old painted boards seen flat: brush strokes, drips, dark joints, greasy hand height, nail heads with rust, a few repairs. 12 boards of 85 mm = 1.02 m wide, 3.65 m high"""
    H, W = 4096, 1152; n = 12; bw = W // n; rn = np.random.default_rng(8); y, x = np.mgrid[0:H, 0:W].astype(np.float32); y /= H; up = 1 - y; c = np.zeros((H, W, 3), np.float32); ro = np.zeros((H, W), np.float32); hh = np.zeros((H, W), np.float32); big = fnoise(W, H, 3, 4, 2); st = np.asarray(Image.fromarray((np.random.default_rng(1).random((H // 64, W)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; fine = fnoise(W, H, 60, 4, 5); grain = np.asarray(Image.fromarray((np.random.default_rng(3).random((H // 24, W // 2)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    for i in range(n):
        s = slice(i * bw, (i + 1) * bw); t = rn.normal(1, .022); warm = rn.normal(0, .010); xx = (x[:, s] - i * bw) / bw; g = np.roll(st[:, s], rn.integers(0, H), 0); q = np.roll(grain[:, s], rn.integers(0, H), 0); col = np.array((.905 + warm, .888, .825 - warm), np.float32) * t; c[:, s] = col * (1 + .035 * (g[..., None] - .5) + .03 * (q[..., None] - .5)); ro[:, s] = .50 + .10 * (g - .5); hh[:, s] = 1.1 * g + .7 * q; e = np.minimum(xx, 1 - xx) * bw; j = np.clip(1 - e / 3.2, 0, 1); dk = np.clip(1 - e / (5 + 9 * fine[:, s]), 0, 1); c[:, s] *= (1 - .72 * j - .18 * dk)[..., None] * np.array([1, .97, .92]); hh[:, s] -= 6 * j; ro[:, s] += .25 * j
        for z in rn.uniform(.03, .97, 7):      # nails, filled or rusty
            for sx in (.28, .72):
                X, Y = (i + sx) * bw + rn.normal(0, 2), z * H; d = np.hypot(x[:, s] - X, (y[:, s] * H - Y) * W / 1.02 / (H / 3.65)); m_ = np.clip(3.6 - d, 0, 1); c[:, s] *= (1 - .55 * m_)[..., None]; rust = np.clip(1 - np.abs(x[:, s] - X) / 3.5, 0, 1) * np.clip((y[:, s] * H - Y) / 6, 0, 1) * np.exp(-np.maximum(y[:, s] * H - Y, 0) / rn.uniform(12, 90)) * rn.choice([0, .3, .6]); c[:, s] *= 1 - rust[..., None] * np.array([.25, .50, .75])
    for _ in range(26): X = rn.uniform(0, W); Y = rn.uniform(0, .5) * H; L = rn.uniform(200, 1500); m_ = np.exp(-((x - X - 3 * np.sin(y * 40)) / rn.uniform(2, 7)) ** 2) * np.clip((y * H - Y) / 60, 0, 1) * np.clip((Y + L - y * H) / 300, 0, 1); c *= 1 - (.16 * m_ * rn.uniform(.4, 1.2))[..., None] * np.array([.6, .85, 1.2])      # old runs
    grease = np.exp(-((up * 3.65 - 1.25) / .42) ** 2) * np.clip(big * 1.5 - .3, 0, 1) * .13; low = np.clip(1 - up * 3.65 / .45, 0, 1) ** 1.6 * (.15 + .40 * fine); high = np.clip((up * 3.65 - 2.7) / .9, 0, 1) * .10 * (.5 + big); c *= (1 - (grease + low + high)[..., None] * np.array([.75, .92, 1.25])); ro += .1 * low - .10 * grease; scr = lines_(W, H, 150, lambda d: (lambda X, Y, a, L: d.line((X, Y, X + L * math.cos(a), Y + L * math.sin(a)), fill=int(rn.uniform(40, 200)), width=1))(rn.uniform(0, W), H * (1 - rn.uniform(.05, .55)), rn.normal(0, .9), rn.exponential(50) + 8), rn, .6); c = c * (1 - .28 * scr[..., None]); hh -= .8 * scr
    save("BOARD", c, ro, hh, 1.1); q = pic(np.clip(c, 0, 1)); q.thumbnail((900, 2000)); q.save(ROOT + "/checks/SHOPS/board_look.jpg", quality=90)
if __name__ == "__main__":
    a = sys.argv[1:] or ["ticks", "shelf", "wall", "rail"]; t = time.time(); [dict(ticks=ticks, shelf=shelf, wall=board, rail=rails)[k]() for k in a]; print(round(time.time() - t, 1), "s")
