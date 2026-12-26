"""assets/town/town_shopboard_base.jpg: the two faces of the grocer's pavement board, chalk by hand, wiped many times   (system python)"""
import cv2, numpy as np, math
from PIL import Image, ImageDraw, ImageFont
R = "C:/Backyard/"; W, H = 1024, 1440; rg = np.random.default_rng(3)
F = lambda n, z: ImageFont.truetype(R + "assets/fonts/" + n, z)
G = lambda s, k=1.: (lambda a: (a - a.mean()) / a.std())(cv2.GaussianBlur(rg.normal(0, 1, (H, W)).astype(np.float32), (0, 0), s, sigmaY=s * k))
def text(L):
    """each line a little crooked, letters not all the same size"""
    im = Image.new("L", (W, H), 0)
    for s, f, z, x, y, a in L:
        t = Image.new("L", (W, H), 0); d = ImageDraw.Draw(t); f_ = F(f, z); w = sum(f_.getlength(c) for c in s); px = x - w / 2
        for c in s: d.text((px, y + rg.normal(0, z * .022)), c, font=f_, fill=255, anchor="lm"); px += f_.getlength(c) * (1 + rg.normal(0, .02))
        im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(t.rotate(a, center=(x, y), resample=Image.BICUBIC))))
    return np.asarray(im, np.float32) / 255
def line(pts, w):
    t = np.zeros((H, W), np.uint8); cv2.polylines(t, [np.array(pts, np.int32)], False, 255, w, cv2.LINE_AA); return t.astype(np.float32) / 255
def face(L, ghost, extra, col2):
    b = np.full((H, W), .030, np.float32) * (1 + .10 * G(60) + .05 * G(3)); sm = np.zeros((H, W), np.float32)
    for _ in range(26):                                                            # strokes of the wiping cloth, in arcs
        x, y, r, a0 = rg.uniform(0, W), rg.uniform(0, H), rg.uniform(250, 600), rg.uniform(-.5, .5); t = np.linspace(a0, a0 + rg.uniform(.6, 1.3), 24); sm += cv2.GaussianBlur(line(np.c_[x + r * np.cos(t) - r * .8, y + r * .5 * np.sin(t)], int(rg.integers(40, 110))), (0, 0), 9) * rg.uniform(.1, .5)
    sm = np.clip(sm, 0, 1.6) * np.clip(.6 + .3 * G(3, .4) + .3 * G(26), 0, 2); g = cv2.GaussianBlur(text(ghost), (0, 0), 5) * .065
    grain = np.clip(.72 + .34 * G(1.0) + .20 * G(2.4), 0, 1); m = text(L); m = np.clip(cv2.GaussianBlur(m, (0, 0), 1.3) * 1.25 * grain, 0, 1); smear = cv2.GaussianBlur(np.roll(m, (4, 14), (0, 1)), (0, 0), 16, sigmaY=5) * .13
    wh = np.array([.70, .69, .64]); c = np.repeat(b[..., None], 3, 2) * [1, 1.02, .99] + (sm * .026 + g + smear)[..., None] * wh; e2 = np.clip(cv2.GaussianBlur(extra, (0, 0), 1.4) * 1.2 * grain, 0, 1)[..., None]; c = c * (1 - m[..., None] * .92) + wh * m[..., None] * .92; c = c * (1 - e2 * .9) + np.array(col2) * e2 * .9
    dust = np.exp(-(H - np.mgrid[0:H, 0:W][0]) / 15.) * np.clip(.55 + .18 * G(40, .2) + .1 * G(3), 0, 1); return np.clip(c + dust[..., None] * .16, 0, 1)
hand, cap = "GochiHand-Regular.ttf", "CabinSketch-Bold.ttf"; und = lambda y, a, b, w=9: line([(x, y + 7 * math.sin(x / 90)) for x in range(a, b, 12)], w)
A = face([("STRAWBERRIES", cap, 128, 512, 210, 1.5), ("from up the road", hand, 88, 500, 345, 1.), ("$3.49", cap, 300, 500, 640, 2.), ("a quart", hand, 104, 640, 850, 2.), ("sweet corn", hand, 108, 360, 1075, 1.), ("4 / $2", cap, 128, 790, 1080, 0.), ("rye bread till 10", hand, 92, 490, 1260, 1.2)], [("PEACHES", cap, 190, 540, 560, -1), ("2 lb for 3", hand, 150, 480, 960, 1)], np.maximum(und(425, 170, 850), und(955, 120, 900, 7)), (.62, .16, .13))
B = face([("COFFEE", cap, 232, 512, 240, 1.), ("99¢", cap, 330, 520, 560, -1.5), ("hot, and strong", hand, 104, 520, 830, 1.), ("ICE  -  MILK  -  EGGS", cap, 82, 512, 1040, .6), ("we carry it home for you", hand, 84, 505, 1215, 1.2)], [("PLUMS", cap, 240, 480, 720, 2), ("today only", hand, 130, 560, 1130, -1)], np.maximum(und(395, 200, 830), und(1125, 170, 860, 6)), (.66, .50, .16))
im = (np.hstack([A, B]) ** (1 / 2.2) * 255).astype(np.uint8); cv2.imwrite(R + "assets/town/town_shopboard_base.jpg", im[..., ::-1], [1, 94]); cv2.imwrite(R + "checks/TOWN/board.jpg", cv2.resize(im[..., ::-1], (1024, 720), interpolation=cv2.INTER_AREA))
