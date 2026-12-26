"""soften.py: printed packaging as it looks after weeks on a shelf. Real ink on real paper: white .80, black .02 (linear), colours never pure, a little grey from handling.
Works on tex/raw/PACKn_base.png (untouched copies, made on the first run), writes tex/PACKn_base.png. python soften.py"""
import os, shutil, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)) + "/tex/"; Image.MAX_IMAGE_PIXELS = None
def one(i):
    n = f"PACK{i}_base.png"; os.makedirs(D + "raw", exist_ok=True)
    if not os.path.exists(D + "raw/" + n): shutil.copy2(D + n, D + "raw/" + n)
    im = Image.open(D + "raw/" + n).convert("RGB"); a = np.asarray(im).astype(np.float32) / 255; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); W, H = im.size; R = np.random.default_rng(i)
    y = (a * [.2126, .7152, .0722]).sum(2, keepdims=True).astype(np.float32); a = y + (a - y) * .84
    def nz(s, b=0): q = Image.fromarray((R.random((max(2, H // s), max(2, W // s))) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC); return np.asarray(q).astype(np.float32)[..., None] / 255 - .5
    g = 1 + .10 * nz(420) + .06 * nz(90) + .05 * nz(9)      # hands, dust, paper
    a = .017 + a * (.79 - .017) * np.float32([1., .985, .945]) * g; a = np.clip(a, 0, 1); a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); Image.fromarray((a * 255 + .5).astype(np.uint8)).save(D + n, compress_level=3); return n
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: print(list(ex.map(one, range(5))))
