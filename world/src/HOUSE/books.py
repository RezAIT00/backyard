"""books.py  covers of the CC0 book set that carry real names or brands (WORLD 66): new invented names, repainted copies in assets/house/books, same file names. The set itself stays as it is. prep.py (PROPS) and HALL take the copies"""
import cv2, os, sys, numpy as np; from PIL import Image, ImageDraw, ImageFont
R = "C:/Backyard"; S = R + "/scene/backyard-pov-scene/assets/ph/decorative_book_set_01/textures/"; O = R + "/assets/house/books/"; os.makedirs(O, exist_ok=True); W = "C:/Windows/Fonts/"
class Book:
    def __init__(s, name): s.name = name + "_1k.png"; im = Image.open(S + s.name); s.al = im.getchannel("A") if im.mode == "RGBA" else None; s.a = np.array(im.convert("RGB")); s.k = s.a.shape[0] / 706      # rectangles below were read off a sheet 706 high
    def rect(s, r): return [int(r[0]), int(round(r[1] * s.k)), int(r[2]), int(round(r[3] * s.k))]
    def wipe(s, r, how="paint", grow=2, thr=26):
        x0, y0, x1, y1 = s.rect(r); c = s.a[y0:y1, x0:x1]
        if how == "flat": rim = np.concatenate([c[0], c[-1], c[:, 0], c[:, -1]]); c[:] = np.median(rim, 0); return
        if how == "red":      # white letters with a soft shadow on a red corner, a dark lens above them: letters and shadow become red, the lens keeps its rim
            l = c.min(2) > 105; m = cv2.dilate(l.astype(np.uint8), np.ones((2 * grow + 3,) * 2, np.uint8)) > 0; rr = (np.arange(y0, y1)[:, None] > y0 + 9 * s.k); c[m & rr & (c[..., 0] > 60)] = RED; c[m & rr & (np.abs(c.astype(int) - RED).max(2) > 40)] = RED; M = np.zeros(s.a.shape[:2], np.uint8); M[y0:y1, x0:x1] = m & ~rr; s.a = cv2.inpaint(s.a, M, 4, cv2.INPAINT_TELEA); return
        g = c.astype(np.float32); bg = np.stack([cv2.medianBlur(c[..., i], 2 * (min(c.shape[:2]) // 2) - 1 if min(c.shape[:2]) < 60 else 61) for i in range(3)], 2).astype(np.float32); m = (np.abs(g - bg).max(2) > thr) if how == "paint" else np.ones(c.shape[:2], bool); m = cv2.dilate(m.astype(np.uint8), np.ones((2 * grow + 1,) * 2, np.uint8)); M = np.zeros(s.a.shape[:2], np.uint8); M[y0:y1, x0:x1] = m; s.a = cv2.inpaint(s.a, M, 5, cv2.INPAINT_TELEA)
        if how != "paint": n = np.random.default_rng(1).normal(0, 1.5, c.shape); s.a[y0:y1, x0:x1] = np.clip(s.a[y0:y1, x0:x1] + n, 0, 255)
    def put(s, r, text, font, size, col, align="l", turn=0, line=1.0):
        x0, y0, x1, y1 = s.rect(r); w, h = x1 - x0, y1 - y0; z = 4; w_, h_ = ((h, w) if turn else (w, h)); L = Image.new("L", (w_ * z, h_ * z), 0); d = ImageDraw.Draw(L); f = ImageFont.truetype(W + font, int(size * z)); b = d.textbbox((0, 0), text, font=f); tw = b[2] - b[0]
        while tw > w_ * z: size *= .97; f = ImageFont.truetype(W + font, int(size * z)); b = d.textbbox((0, 0), text, font=f); tw = b[2] - b[0]
        x = {"l": -b[0], "r": w_ * z - tw - b[0], "c": (w_ * z - tw) / 2 - b[0]}[align]; y = (h_ * z - (b[3] - b[1])) / 2 - b[1]; d.text((x, y), text, font=f, fill=255); L = L.resize((w_, h_), Image.LANCZOS)
        if turn: L = L.rotate(-90 if turn > 0 else 90, expand=True)
        m = np.asarray(L, np.float32)[..., None] / 255; c = s.a[y0:y1, x0:x1].astype(np.float32); s.a[y0:y1, x0:x1] = np.clip(c * (1 - m) + np.array(col, np.float32) * m, 0, 255)
    def swap(s, r, text, font, size, col, align="l", turn=0, how="paint", **k): s.wipe(r, how, **k); s.put(r, text, font, size, col, align, turn)
    def save(s):
        im = Image.fromarray(s.a)
        if s.al: im.putalpha(s.al)
        im.save(O + s.name); print(s.name)
WH, BK = (250, 250, 250), (12, 12, 12)
b = Book("book_hardcover_01_cover65"); b.swap((624, 62, 850, 112), "Orla Tennick", "seguisb.ttf", 38, WH, "c"); b.swap((500, 78, 526, 172), "Orla Tennick", "segoeui.ttf", 15.5, WH, "c", 1); b.swap((282, 136, 426, 160), "Harlan Teviot", "segoeui.ttf", 18.5, WH, "r"); b.swap((272, 429, 418, 450), "Professor Tennick", "segoeui.ttf", 16, WH, "l"); b.save()
b = Book("book_softcover_01_cover12"); b.swap((590, 32, 1000, 243), "Negatives", "Inkfree.ttf", 118, BK, "c", how="flat"); b.a[b.rect((0, 0, 0, 0))[1]:, :] = b.a; b.swap((462, 32, 560, 226), "Negatives", "Inkfree.ttf", 46, WH, "c", 1, "flat"); b.save()
b = Book("book_softcover_01_cover67"); b.swap((612, 160, 962, 229), "KELLAND", "segoeuil.ttf", 78, WH, "c", thr=14); b.swap((500, 46, 530, 230), "ARTHUR KELLAND", "segoeuil.ttf", 21, WH, "c", 1, thr=12); b.swap((288, 118, 390, 139), "N. Ferriby", "segoeui.ttf", 14.5, BK, "r"); b.swap((300, 203, 390, 224), "M. Oster", "segoeui.ttf", 14.5, BK, "r"); b.save()
b = Book("book_softcover_01_cover78"); G = (205, 172, 118); b.swap((270, 355, 416, 382), "Lena Wardle", "cambria.ttc", 22, G, "r", how="flat"); b.swap((296, 497, 416, 524), "Ann Bellamy", "cambria.ttc", 22, G, "r", how="flat"); b.save()
b = Book("book_softcover_01_cover59"); b.swap((272, 471, 416, 500), "Cora Goodwin", "cambria.ttc", 22, (232, 214, 232), "r", how="flat"); b.save()
b = Book("book_hardcover_01_cover54"); RD = (178, 32, 36); b.swap((670, 622, 920, 672), "Mark Ostby", "segoeui.ttf", 40, BK, "c", how="flat"); b.swap((497, 128, 528, 292), "Mark Ostby", "segoeui.ttf", 23, RD, "c", 1, "flat"); b.swap((194, 107, 291, 126), "Mark Ostby", "segoeuib.ttf", 14.5, BK, "c", how="flat"); b.swap((66, 427, 350, 445), "Mark Ostby (born November 19, 1955)", "seguisb.ttf", 14.5, WH, "l", how="flat"); b.swap((66, 501, 400, 520), "40 works and six-time winner of the Comet.", "segoeui.ttf", 14.5, WH, "l", how="flat"); b.swap((290, 358, 405, 376), "W. Mandrell", "segoeui.ttf", 14, BK, "r", how="flat"); YE = (247, 225, 22)
for r, t in (((868, 519, 946, 536), "COMET"), ((858, 548, 954, 566), "ORION")): b.a[slice(*b.rect(r)[1::2]), slice(*b.rect(r)[0::2])] = np.median(b.a[slice(*b.rect((880, 566, 930, 568))[1::2]), 880:930].reshape(-1, 3), 0); b.put(r, t, "ariblk.ttf", 17, RD, "c")
b.save()
b = Book("book_hardcover_01_cover34"); b.swap((652, 52, 918, 92), "Patrick J. Ostrey", "segoeuib.ttf", 34, WH, "c", thr=14); b.swap((499, 122, 525, 272), "Patrick J. Ostrey", "seguisb.ttf", 17, BK, "c", 1); b.swap((262, 370, 362, 389), "Jonathan Rusk", "segoeui.ttf", 14.5, BK, "r"); b.swap((252, 427, 348, 446), "Gale Corrin", "segoeui.ttf", 14.5, BK, "r"); b.save()
b = Book("book_hardcover_01_cover75"); b.wipe((150, 565, 300, 583), grow=2, thr=18); b.wipe((56, 624, 160, 646), grow=2, thr=18); b.save()
b = Book("catalogue_softcover_01_cover57"); b.swap((606, 52, 860, 240), "", "verdanab.ttf", 50, BK, how="flat"); [b.put((614, 52 + 62 * i, 860, 112 + 62 * i), t, "verdanab.ttf", 49, BK) for i, t in enumerate(("The", "Shared", "Desk"))]; b.swap((498, 46, 527, 346), "THE SHARED DESK", "verdanab.ttf", 21, BK, "c", 1, "flat"); b.save()
# the magazines (the 27th issue lies on top on the coffee table and in the kitchen)
RED = (200, 30, 38); b = Book("magazine_01_cover50"); b.wipe((782, 636, 1024, 706), grow=3, thr=60, how="red"); b.put((792, 640, 1012, 671), "ZOOMS", "ariblk.ttf", 38, WH, "c"); b.put((786, 669, 1018, 701), "\u201cREVISITED\u201d", "ariblk.ttf", 33, WH, "c")
for r in ((818, 531, 841, 541), (840, 530, 854, 541), (850, 533, 868, 547)): c = b.a[slice(*b.rect(r)[1::2]), slice(*b.rect(r)[0::2])]; q = c.max(2) > 52; c[q] = (30, 30, 33); c[:] = np.where(cv2.dilate(q.astype(np.uint8), np.ones((3, 3), np.uint8))[..., None] > 0, cv2.GaussianBlur(c, (3, 3), 0), c)      # maker's name on the lens
b.wipe((926, 580, 946, 608), grow=2, thr=14)
b.wipe((526, 562, 706, 575), grow=2, thr=14); b.swap((542, 139, 735, 155), "The outdoor picture monthly", "arialbd.ttf", 12.5, WH, thr=12); b.wipe((503, 555, 520, 702), "flat")
b.swap((10, 8, 142, 50), "OPEN SKY", "bahnschrift.ttf", 25, WH, "c", how="flat"); b.wipe((104, 138, 396, 256), grow=3, thr=24); b.put((104, 176, 396, 226), "OPEN SKY", "bahnschrift.ttf", 56, BK, "c"); b.put((104, 230, 396, 254), "Free skies, for everyone.", "bahnschrift.ttf", 19, BK, "c"); b.swap((84, 636, 412, 690), "OPEN SKY PICTURES", "bahnschrift.ttf", 34, WH, "c", how="flat"); b.save()
PU = (108, 30, 78); b = Book("magazine_01_cover43"); b.swap((24, 557, 112, 574), "Visit the north", "arialbd.ttf", 12, PU, how="flat"); b.swap((132, 618, 312, 635), "YOUR TRAVEL DESK", "arialbd.ttf", 13, PU, how="flat"); b.swap((330, 652, 474, 684), "The North", "georgiai.ttf", 20, WH, "r", how="flat"); b.save()
if len(sys.argv) > 1:
    L = sorted(os.listdir(O)); T = Image.new("RGB", (2048, 730 * ((len(L) + 1) // 2)))
    for i, n in enumerate(L): im = Image.open(O + n).convert("RGB"); T.paste(im, ((i % 2) * 1024, i // 2 * 730))
    T.save(sys.argv[1], quality=92)
