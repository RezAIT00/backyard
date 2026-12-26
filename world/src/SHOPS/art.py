"""Drawing helpers for every label, spine, sign and poster in the shops (plain Python + PIL, no Blender).
Atlas("LABELS", 4096).put("tomato_can", img) ... .save()  -> tex/LABELS_base.png (+_orm, _n) and tex/LABELS.json {name: [u0,v0,u1,v1, width/height]}"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps, ImageEnhance
import numpy as np, json, os, random, math
HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); TEX = HERE + "/tex/"; ROOT = HERE.rsplit("/world/", 1)[0]; FD = ROOT + "/assets/fonts/"; WF = "C:/Windows/Fonts/"
Image.MAX_IMAGE_PIXELS = None
_fc = {}
def font(name, size):
    k = (name, int(size))
    if k not in _fc:
        n, _, var = name.partition("@"); p = FD + n if os.path.exists(FD + n) else WF + n; f = ImageFont.truetype(p, max(4, int(size)))
        if var:
            try: f.set_variation_by_axes([float(x) for x in var.split(",")])
            except Exception: pass
        _fc[k] = f
    return _fc[k]
def tsize(s, f, tr=0): b = f.getbbox(s, anchor="ls"); return b[2] - b[0] + tr * max(len(s) - 1, 0), b[3] - b[1], b
def fit(s, name, w, h, tr=0., start=None):
    """largest font so that s fits into w x h. tr = tracking as a part of the size"""
    lo, hi = 4, int(start or h * 2.2)
    while lo < hi:
        m = (lo + hi + 1) // 2; a, b, _ = tsize(s, font(name, m), tr * m)
        if a <= w and b <= h: lo = m
        else: hi = m - 1
    return lo
def text(im, xy, s, name, size, col, anchor="mm", tr=0., stroke=0, scol=None, w=None, h=None, shadow=None):
    """draws s; anchor l/m/r + t/m/b measured on the ink itself. w,h: shrink to fit. returns ink box"""
    if w or h: size = min(size or 9999, fit(s, name, w or 1e9, h or 1e9, tr, start=size or (h or w) * 2))
    f = font(name, size); t = tr * size; tw, th, b = tsize(s, f, t); x = xy[0] - {"l": 0, "m": tw / 2, "r": tw}[anchor[0]] - b[0]; y = xy[1] - {"t": b[1], "m": (b[1] + b[3]) / 2, "b": b[3], "s": 0}[anchor[1]]; d = ImageDraw.Draw(im)
    def go(dx, dy, c, st=0, sc=None):
        if not t: d.text((x + dx, y + dy), s, font=f, fill=c, anchor="ls", stroke_width=st, stroke_fill=sc)
        else:
            q = x + dx
            for i, ch in enumerate(s): d.text((q, y + dy), ch, font=f, fill=c, anchor="ls", stroke_width=st, stroke_fill=sc); q += f.getlength(s[i:i + 2]) - (f.getlength(s[i + 1]) if i + 1 < len(s) else 0) + t
    if shadow: go(shadow[0], shadow[1], shadow[2])
    go(0, 0, col, stroke, scol); return (x + b[0], y + b[1], x + b[0] + tw, y + b[3])
def wrap(s, name, size, w):
    f = font(name, size); out, l = [], ""
    for q in s.split():
        if f.getlength((l + " " + q).strip()) <= w: l = (l + " " + q).strip()
        else: out.append(l); l = q
    return [x for x in out + [l] if x]
def para(im, box, s, name, size, col, lead=1.25, align="l", just=False):
    """text block; returns y after the last line"""
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(im); f = font(name, size); y = y0
    for p in s.split("\n"):
        L = wrap(p, name, size, x1 - x0)
        for i, l in enumerate(L):
            if y + size > y1: return y
            if just and i < len(L) - 1 and " " in l:
                ws = l.split(" "); sp = (x1 - x0 - sum(f.getlength(q) for q in ws)) / (len(ws) - 1); x = x0
                for q in ws: d.text((x, y), q, font=f, fill=col); x += f.getlength(q) + sp
            else: d.text(({"l": x0, "m": (x0 + x1) / 2 - f.getlength(l) / 2, "r": x1 - f.getlength(l)}[align], y), l, font=f, fill=col)
            y += size * lead
    return y
def curve(im, cx, cy, r, s, name, size, col, up=True, tr=0.):
    """text on a circle"""
    f = font(name, size); tot = sum(f.getlength(c) + tr * size for c in s) - tr * size; a = -tot / 2 / r
    for c in s:
        w = f.getlength(c); m = a + w / 2 / r; g = Image.new("L", (int(size * 2.4),) * 2, 0); ImageDraw.Draw(g).text((size * 1.2, size * 1.55), c, font=f, fill=255, anchor="ms"); g = g.rotate(-math.degrees(m) if up else math.degrees(m), Image.BICUBIC, center=(size * 1.2, size * 1.55)); x, y = (cx + r * math.sin(m), cy - r * math.cos(m)) if up else (cx + r * math.sin(m), cy + r * math.cos(m)); im.paste(col, (int(x - size * 1.2), int(y - size * 1.55)), g); a += (w + tr * size) / r
def fnoise(w, h, f=8, oct=5, seed=0, gain=.55):
    """fractal noise 0..1 (not tiling), f = cells across the long side"""
    r = np.random.default_rng(seed); a = np.zeros((h, w), np.float32); g, tot = 1., 0.; L = max(w, h)
    for o in range(oct):
        n = f * 2 ** o; gw, gh = max(2, int(n * w / L) + 2), max(2, int(n * h / L) + 2)
        if gw > w * 1.5 and gh > h * 1.5: break
        a += g * np.asarray(Image.fromarray(r.random((gh, gw), np.float32)).resize((w, h), Image.BICUBIC)); tot += g; g *= gain
    a /= tot; return np.clip((a - .5) * 1.9 + .5, 0, 1)
def tnoise(n, f=4, oct=6, seed=0, gain=.55, asp=1):
    """tiling fractal noise n x n, 0..1. asp > 1 stretches along x"""
    r = np.random.default_rng(seed); a = np.zeros((n, n), np.float32); g, tot = 1., 0.
    for o in range(oct):
        cy = f * 2 ** o; cx = max(1, cy // asp)
        if cy > n // 2: break
        q = r.random((cy, cx), np.float32); q = np.pad(q, 3, mode="wrap"); ky, kx = n / cy, n / cx; im = Image.fromarray(q).resize((int(round((cx + 6) * kx)), int(round((cy + 6) * ky))), Image.BICUBIC); a += g * np.asarray(im)[int(3 * ky):int(3 * ky) + n, int(3 * kx):int(3 * kx) + n]; tot += g; g *= gain
    a /= tot; return np.clip((a - .5) * 1.9 + .5, 0, 1)
def normal(h, k=4., tile=True):
    """height 0..1 -> DirectX normal picture"""
    if tile: dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    else: dy, dx = np.gradient(h)
    n = np.stack([-dx * k, -dy * k, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return Image.fromarray(((n * .5 + .5) * 255 + .5).astype(np.uint8))      # image y runs down = DirectX green down
def arr(im): return np.asarray(im.convert("RGB"), np.float32) / 255
def pic(a): return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return tuple(int(x + (y - x) * t) for x, y in zip(a, b))
def aged(im, amt=.5, seed=0, tone=(.93, .84, .66), edge=True):
    """paper gets old: yellowing, stains, lighter rubbed edges"""
    a = arr(im); h, w = a.shape[:2]; n = fnoise(w, h, 5, 5, seed); t = np.array(tone, np.float32); a = a * (1 - amt * .5 * n[..., None] * (1 - t)) * (1 - amt * .12 * fnoise(w, h, 40, 3, seed + 1)[..., None]); m = amt * .18 * n[..., None]; a = a * (1 - m) + (a * .6 + .4 * t) * m
    if edge: y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / max(4, .03 * min(w, h)); e = np.clip(1 - e, 0, 1) ** 2; a = a * (1 - amt * .35 * (e * (n + .3))[..., None] * (1 - t))
    return pic(a)
class Atlas:
    def __init__(s, name, W=4096, H=None, bg=(128, 120, 110), pad=6): s.name, s.W, s.H, s.pad = name, W, H or W, pad; s.im = Image.new("RGB", (s.W, s.H), bg); s.o = Image.new("RGB", (s.W, s.H), (255, 160, 0)); s.n = Image.new("RGB", (s.W, s.H), (128, 128, 255)); s.x = s.y = s.rh = 0; s.R = {}; s.hasn = False; s.sky = np.zeros(s.W // max(1, s.W // 1024), int)
    def put(s, key, im, orm=None, n=None):
        w, h = im.size; p = s.pad; W2, H2 = w + 2 * p, h + 2 * p; k = max(1, s.W // 1024); c = -(-W2 // k); sk = s.sky      # lowest place along the skyline
        t = np.lib.stride_tricks.sliding_window_view(sk, c).max(1) if c <= len(sk) else np.array([s.H]); i = int(t.argmin())
        if t[i] + H2 > s.H: raise RuntimeError(f"atlas {s.name} full at {key} ({len(s.R)} in)")
        s.x, s.y = i * k, int(t[i]); sk[i:i + c] = s.y + H2
        def paste(dst, q):
            if isinstance(q, tuple): dst.paste(q, (s.x, s.y, s.x + w + 2 * p, s.y + h + 2 * p)); return
            q = q.convert("RGB"); a = np.pad(np.asarray(q), ((p, p), (p, p), (0, 0)), mode="edge"); dst.paste(Image.fromarray(a), (s.x, s.y))
        paste(s.im, im)
        if orm is not None: paste(s.o, orm)
        if n is not None: paste(s.n, n); s.hasn = True
        x, y = s.x + p, s.y + p; s.R[key] = [x / s.W, 1 - (y + h) / s.H, (x + w) / s.W, 1 - y / s.H, w / h]
    def save(s, orm_div=2, n_div=2):
        s.im.save(TEX + s.name + "_base.png", compress_level=3); s.o.resize((s.W // orm_div, s.H // orm_div), Image.BOX).save(TEX + s.name + "_orm.png", compress_level=3)
        if s.hasn: s.n.resize((s.W // n_div, s.H // n_div), Image.BOX).save(TEX + s.name + "_n.png", compress_level=3)
        json.dump(s.R, open(TEX + s.name + ".json", "w")); print("saved", s.name, len(s.R), "used", round(float(s.sky.mean() / s.H), 2))
