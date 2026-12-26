"""my picture between two photographs of the same kind of view.  python compare.py ue|film [names]  -> checks/SHOPS/cmp_NAME.jpg, cmp_all.jpg"""
import sys; from PIL import Image
R = "C:/Backyard/checks/SHOPS/"; V = dict(door=("ramatgan", "boston"), aisle=("boston", "shelf7"), counter=("counter7", "till7"), shelf=("cans", "sauces"), veg=("coop", "veg"), street=("window1", "window2"), produce=("farmshop", "crates"), bread=("bread1", "bread2"))
def fit(p, w, h):
    i = Image.open(p).convert("RGB"); k = max(w / i.width, h / i.height); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); x, y = (i.width - w) // 2, (i.height - h) // 2; return i.crop((x, y, x + w, y + h))
src = sys.argv[1]; out = []
for n in sys.argv[2:] or list(V)[:6]:
    a, b = V[n]; f = R + (f"{src}/{n}.png" if src[:2] == "ue" else f"f_GROCER_{n}.jpg"); S = Image.new("RGB", (960 + 2 * 640 + 16, 540)); S.paste(fit(f"{R}photos/{a}.jpg", 640, 540), (0, 0)); S.paste(fit(f, 960, 540), (648, 0)); S.paste(fit(f"{R}photos/{b}.jpg", 640, 540), (1616, 0)); S.save(f"{R}cmp_{n}.jpg", quality=92); out.append(S)
A = Image.new("RGB", (out[0].width, 548 * len(out))); [A.paste(s, (0, i * 548)) for i, s in enumerate(out)]; A.save(R + "cmp_all.jpg", quality=90); print(A.size)
