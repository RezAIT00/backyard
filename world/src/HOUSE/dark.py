"""dark.py FILM.mp4 WALKFOLDER [T0 T1] [step=.25]   how dark is a walk: time, place, exposure (frames.csv), middle and mean brightness on screen 0..255, share of the picture under 16 (black). Places by film metres: entry, hall, living, out"""
import sys, csv, subprocess, numpy as np
f, d = sys.argv[1:3]; q = [a for a in sys.argv[3:] if "=" not in a]; st = float(next((a[5:] for a in sys.argv if a.startswith("step=")), .25)); W, H = 320, 180
E = list(csv.DictReader(open(d + "/eye.csv"))); t = np.cumsum([float(r["dt"]) for r in E]); X = np.array([(float(r["x"]), float(r["y"])) for r in E])
try: V = list(csv.DictReader(open(d + "/frames.csv"))); k = next(c for c in V[0] if c.lower().startswith("ev") or c.lower() == "exposure"); ev = np.array([float(r[k]) for r in V])
except Exception as e: ev = None
t0, t1 = (float(q[0]), float(q[1])) if len(q) > 1 else (0, t[-1])
p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", f, "-vf", f"fps={1 / st},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout; G = np.frombuffer(p, np.uint8).reshape(-1, H, W)
def where(x, y): return "entry" if .4 < x < 3.2 and -9.3 < y < -5.6 else "hall" if -.85 < x <= .4 and -8.5 < y < -5.6 else "study" if x <= -.85 and -9.3 < y < -5.6 else "living" if y > -5.6 and y < -.1 else "out"
R = {}
for i, g in enumerate(G):
    T = t0 + i * st; j = min(int(np.searchsorted(t, T)), len(t) - 1); x, y = X[j]; w = where(x, y); m = (T, w, x, y, ev[min(j, len(ev) - 1)] if ev is not None else 0, np.median(g), g.mean(), (g < 16).mean() * 100); R.setdefault(w, []).append(m); print("%6.2f %-7s %6.2f %6.2f  ev %5.2f  middle %4.0f mean %4.0f  black %3.0f%%" % m)
for w, m in R.items(): m = np.array([a[5:] for a in m]); print(f"{w:7s} n {len(m):3d}  middle {np.median(m[:, 0]):4.0f} (lowest {m[:, 0].min():3.0f})  mean {m[:, 1].mean():4.0f} (lowest {m[:, 1].min():3.0f})  black at most {m[:, 2].max():3.0f}%")
