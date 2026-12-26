import sys, numpy as np, prev, small
from concurrent.futures import ProcessPoolExecutor
def one(n):
    m = small.make([n])[n]; lo, hi = m.bounds(); s = max(hi - lo); P, N, C = prev.pts(m, dens=2.2e5 / s ** 2 * (1 if m.nt < 1e5 else .5)); return prev.splat(P - (lo + hi) / 2 * [1, 1, 0], N, C, 330 / s, 360, 360, 0, lo[2] - .02 * s, .5, .28)
if __name__ == "__main__":
    names = [b + "_" + v for b in small.TAB for v in "ab"[: 1 if len(sys.argv) < 3 else 2]]; names = [n for n in names if n[:-2] in small.TAB and "abcdef".index(n[-1]) < len(small.TAB[n[:-2]])]
    with ProcessPoolExecutor(8) as ex: I = list(ex.map(one, names))
    from PIL import Image, ImageDraw
    for k in range(0, len(I), 21):
        q = I[k:k + 21]; im = np.ones((3 * 360, 7 * 360, 3)); 
        for j, a in enumerate(q): im[j // 7 * 360:(j // 7 + 1) * 360, j % 7 * 360:(j % 7 + 1) * 360] = a
        p = Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype("u1")); d = ImageDraw.Draw(p); [d.text((j % 7 * 360 + 6, j // 7 * 360 + 4), names[k + j], fill=(0, 0, 0)) for j in range(len(q))]; p.save(sys.argv[1] + f"{k//21}.jpg", quality=88)
