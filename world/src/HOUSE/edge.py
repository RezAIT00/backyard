"""edge.py  the right curtain's side edge folded to the window at the top and to the room below, through itself (z 1.87). unfold(G) lays the last columns open: the sheet runs on and curls softly to the window"""
import numpy as np
def unfold(G, first=5, last=5):
    """G (rows, cols, 3) film metres. The turned part = columns beyond the point where the row turns back in x"""
    G = G.astype(np.float64).copy(); nr, nc = G.shape[:2]; m = int(np.median(np.argmax(G[:, :, 0], 1))); j = m - 1                    # one and the same column in all rows, so nothing jumps
    seg = np.linalg.norm(np.diff(G[:, :, :2], axis=1), axis=2); t = G[:, j, :2] - G[:, j - 3, :2]; a0 = np.arctan2(t[:, 1], t[:, 0]); k = np.exp(-.5 * (np.arange(-24, 25) / 8.) ** 2); k /= k.sum(); a0 = np.convolve(np.pad(np.clip(a0, -.7, .35), 24, "edge"), k, "valid")
    for c in range(j + 1, nc):
        a = a0 + (c - j) * .16; l = np.minimum(seg[:, c - 1], .012); G[:, c, 0] = G[:, c - 1, 0] + np.cos(a) * l; G[:, c, 1] = G[:, c - 1, 1] + np.sin(a) * l
    return G, m
if __name__ == "__main__":
    from PIL import Image, ImageDraw
    w = np.load("C:/Backyard/world/src/HOUSE/look.npz")["curt"].reshape(152, 49, 3); q = np.argmax(w[:, :, 0], 1); print("column of the largest x", np.unique(q, return_counts=True)); N, m = unfold(w); print("m", m, "x max", w[:, :, 0].max(), N[:, :, 0].max(), "y", N[:, m - 1:, 1].min(), N[:, m - 1:, 1].max(), "row jump", np.abs(np.diff(N[:, m:], axis=0)).max(), "old", np.abs(np.diff(w[:, m:], axis=0)).max())
    im = Image.new("RGB", (1800, 1290), "white"); d = ImageDraw.Draw(im)
    for i, z in enumerate((2.165, 2.12, 2.02, 1.9, 1.86, 1.7, 1.3, .7, .05)):
        r = np.argmin(np.abs(w[:, 40, 2] - z)); ox, oy = (i % 3) * 600, (i // 3) * 430; f = lambda p: (ox + (p[0] + 1.50) * 3300, oy + 380 - (p[1] + .32) * 2300)
        d.line([f(p) for p in w[r]], fill=(200, 60, 60), width=1); d.line([f(p) for p in N[r]], fill="black", width=2); d.text((ox + 8, oy + 8), f"z {w[r, 40, 2]:.2f}  red old, black new", fill="blue"); d.line([(ox, oy), (ox + 600, oy)], fill="blue")
    im.save("C:/Backyard/checks/HOUSE/cur.png")
