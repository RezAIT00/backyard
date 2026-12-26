"""hallsheet.py FOLDER OUT.jpg    left the frame of the old film, right the new picture of the same place and exposure; prints middle, mean and black share"""
import sys, cv2, json, subprocess, numpy as np
R = "C:/Backyard"; D, O = sys.argv[1:3]; J = json.load(open(R + "/world/src/HOUSE/hall102.json")); rows = []
f = lambda g: (np.median(g), g.mean(), (g < 16).mean() * 100)
for s in J["shots"]:
    n = s["name"]; b = cv2.imread(f"{D}/{n}.png")
    if b is None: continue
    b = cv2.resize(b, (640, 360), interpolation=cv2.INTER_AREA); m = f(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY))
    if n[:4] in ("rev_", "fwd_"):
        t = int(n[4:]) / 100; p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", f"{R}/checks/WORLD/inspect/film/h3_{n[:3]}.mp4", "-frames:v", "1", "-vf", "scale=640:360", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout; a = np.frombuffer(p, np.uint8).reshape(360, 640, 3); k = f(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)); rows.append(np.hstack([a, b])); print(f"{n:10s} ev {s['ev']:5.2f}  old {k[0]:4.0f} {k[1]:4.0f} {k[2]:3.0f}%   new {m[0]:4.0f} {m[1]:4.0f} {m[2]:3.0f}%")
    else: print(f"{n:10s} ev {s['ev']:5.2f}  new {m[0]:4.0f} {m[1]:4.0f} {m[2]:3.0f}%")
if len(rows) % 2: rows.append(np.zeros_like(rows[0]))
h = len(rows) // 2; cv2.imwrite(O, np.hstack([np.vstack(rows[:h]), np.vstack(rows[h:])]), [1, 88])
