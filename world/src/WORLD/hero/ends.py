"""ends.py STORE|HOME    the last flags stick out over the end of the map by up to 1.3 m and show its last row, drawn out (clamp, see xmat.unreal). So nothing small may lie on that row:
gum and leaf prints that touch it are taken off, cracks run out over the last 6 cm, blotches and worn places become even over the last 40 cm. Pavement only. paint.py calls calm() before it writes; alone it works on the finished PNGs."""
import sys, os, json, numpy as np, cv2
R = os.path.expanduser("~/demos/backyard-pov").replace("\\", "/")
def calm(u1, u2, n, V):
    """arrays as in the files (b g r a), V = [(v0, v1), ...] of the pavements in metres across (+ = left), 22 m high"""
    h, w = u1.shape[:2]; px = h / 22.; row = lambda v: int(round((11. - v) * px))
    for flip in (False, True):
        a, b, c = (x[:, ::-1] if flip else x for x in (u1, u2, n))
        for v0, v1 in V:
            i, j = sorted((row(v0), row(v1))); i += 8; j -= 8; A, B, C = a[i:j], b[i:j], c[i:j]; x = np.arange(w)
            for ch in (0, 1):
                k, L = cv2.connectedComponents((A[:, :400, ch] > 6).astype(np.uint8)); t = np.setdiff1d(np.unique(L[:, 0]), [0]); m = np.isin(L, t); A[:, :400, ch][m] = 0
            A[:, :14, 2] = np.maximum(A[:, :14, 2], (255 * (1 - x[:14] / 14.)).astype(np.uint8))
            f = np.clip(1 - x[:80] / 80., 0, 1); f = (f * f * (3 - 2 * f))[None]
            for ch in (0, 1): q = B[:, :80, ch].astype(np.float32); s = cv2.GaussianBlur(B[:, :80, ch].astype(np.float32).mean(1, keepdims=True), (1, 0) if False else (1, 401), 0, 0, 120, cv2.BORDER_REPLICATE).reshape(-1, 1); B[:, :80, ch] = np.clip(q + (s - q) * f + .5, 0, 255).astype(np.uint8)
            g = np.clip(1 - x[:14] / 14., 0, 1)[None, :, None]; q = C[:, :14].astype(np.float32); C[:, :14] = (q + (np.array([255., 128., 128.], np.float32) - q) * g + .5).astype(np.uint8)
def rows(P): F = json.load(open(f"{R}/world/src/WORLD/hero/layout_{P}.json"))["flags"]; return [(min(min(f["v"]) for f in F if f["side"] == m) * m, max(max(f["v"]) for f in F if f["side"] == m) * m) for m in (1, -1)]
if __name__ == "__main__":
    P = sys.argv[1]; f = [f"{R}/world/hero/{P}_{k}.png" for k in ("u1", "u2", "n")]; I = [cv2.imread(x, -1) for x in f]; O = [x.copy() for x in I]; print(P, rows(P)); calm(*I, rows(P))
    for x, i, o in zip(f, I, O):
        d = np.abs(i.astype(int) - o).reshape(*i.shape).max(2); r, c = np.nonzero(d); print(os.path.basename(x), len(r), "points changed, columns", c.min() if len(c) else "-", c.max() if len(c) else "-", "between", sorted(set(np.where(c < 4096, c, 8191 - c)))[-1:] if len(c) else "")
        cv2.imwrite(x, i, [cv2.IMWRITE_PNG_COMPRESSION, 2])
