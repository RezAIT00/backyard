"""shade.py: which of my trees shade the film's back lawn (x -8..8, y 0..17)? Rays towards the sun through every crown (ellipsoid from the mesh size)."""
import json, glob, os, numpy as np, scatter
S = np.array([-.434, .695, .574]); S /= np.linalg.norm(S); L = json.load(open(scatter.OUT + "/lib.json")); gx, gy = np.meshgrid(np.arange(-7.75, 8, .5), np.arange(.25, 17, .5)); P = np.stack([gx.ravel(), gy.ravel(), 0 * gx.ravel()], 1); any_ = np.zeros(len(P), bool); R = []
def share(m, x, y, k, z=0.):
    """part of the lawn that the crown of mesh m, standing at x, y with scale k, keeps out of the sun"""
    w, d, h = L[m]["size"]; e = np.array([w * .46, d * .46, h * .38]) * k; q = np.array([x, y, z + h * k * .62]); o = (P - q) / e; v = S / e; b = (o * v).sum(1); hit = (b * b - (v @ v) * ((o * o).sum(1) - 1) > 0) & (-b > 0); return hit
if __name__ == "__main__":
  for f in glob.glob(scatter.OUT + "/plant/FL_*/T_*.inst"):
      m = os.path.basename(f)[:-5]; lv = os.path.basename(os.path.dirname(f)); X = np.fromfile(f, "f4").reshape(-1, 4, 4); h = L[m]["size"][2]
      for A in X:
          k = np.linalg.norm(A[:3, 0]); c = np.array([A[0, 3], -A[1, 3], A[2, 3]]) / 100
          if abs(c[0]) > 70 or not -5 < c[1] < 90: continue
          hit = share(m, c[0], c[1], k, c[2])
          if hit.any(): R.append((hit.mean(), lv, m, round(float(c[0]), 1), round(float(c[1]), 1), round(h * k, 1))); any_ |= hit
  print("lawn in the shade of my crowns", round(any_.mean(), 2)); [print(f"{a:.2f}", *r) for a, *r in sorted(R, reverse=True)[:16]]
  