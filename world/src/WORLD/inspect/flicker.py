"""Flicker in the picture: the camera goes on by 2 mm per picture in four steps, everything else stands still. What jumps back and forth is a fault (faces in one plane, too thin lines, noise).
flicker.py shots SHOTS.json OUT.json [step=0.002]    from a list of cameras makes five pictures each (NAME_f0..f4)
flicker.py look FOLDER SHEET.jpg [n=12]               compares the five pictures of every camera, writes a table and a sheet of the worst spots (three crops in a row = f0 f1 f2)
Pictures: MAP=/Game/Maps/Test_HERO_STORE ./shots.sh OUT.json"""
import sys, os, json, glob, numpy as np
a = [x for x in sys.argv[1:] if "=" not in x]; kv = dict(x.split("=") for x in sys.argv[1:] if "=" in x)
if a[0] == "shots":
    J = json.load(open(a[1])); st = float(kv.get("step", .002)); S = []
    for s in J["shots"]:
        if s["name"].startswith("_"): continue
        f = np.array(s["fwd"], float); f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r = r / max(np.linalg.norm(r), 1e-6); d = .55 * f + .8 * r + np.array([0, 0, .25]); d /= np.linalg.norm(d)      # forwards and sideways, like a slow step
        for i in range(5): S.append(dict(s, name=f"{s['name']}_f{i}", pos=[round(float(x), 5) for x in np.array(s["pos"]) + d * st * i], **({"settle": int(kv.get("settle", 40))} if i else {})))
    J.update(out=J["out"].rstrip("/") + "_flick", shots=S, measure=5); json.dump(J, open(a[2], "w")); print(len(S), "pictures ->", J["out"])
else:
    import cv2
    D, out = a[1], a[2]; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); R = []; rd = lambda f: cv2.imread(f) if os.path.exists(f) else None
    ex = "png" if glob.glob(D + "/*_f0.png") else "jpg"
    for f0 in sorted(glob.glob(f"{D}/*_f0.{ex}")):
        n = os.path.basename(f0)[:-7]; I = [rd(f"{D}/{n}_f{i}.{ex}") for i in range(5)]
        if any(x is None for x in I): print("missing pictures", n); continue
        G = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in I]; h, w = G[0].shape; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); m = G[2]; s = []
        for j in range(5):
            if j == 2: s.append(m.astype(np.float32)); continue
            fl = dis.calc(m, G[j], None); s.append(cv2.remap(G[j], gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LINEAR).astype(np.float32))
        d = [s[i + 1] - s[i] for i in range(4)]; z = np.minimum.reduce([np.maximum(0, -d[i] * d[i + 1]) for i in range(3)]) ** .5; z = cv2.blur(z, (9, 9)); z[:12] = z[-12:] = 0; z[:, :12] = z[:, -12:] = 0; tot = float(z.mean()); q = z.copy()
        for _ in range(4):
            y, x = np.unravel_index(q.argmax(), q.shape); v = float(q[y, x])
            if v < 2: break
            R.append((v, n, int(x), int(y), tot)); q[max(0, y - 120):y + 120, max(0, x - 160):x + 160] = 0
    R.sort(reverse=True); rows = []
    for v, n, x, y, t in R[:int(kv.get("n", 12))]:
        c = []; x0, y0 = min(max(0, x - 160), w - 320), min(max(0, y - 120), h - 240)
        for i in range(3): c.append(cv2.imread(f"{D}/{n}_f{i}.{ex}")[y0:y0 + 240, x0:x0 + 320])
        c = np.hstack(c); cv2.putText(c, f"{n} ({x},{y}) {v:.0f}", (6, 20), 0, .6, (0, 255, 255), 2); rows.append(c)
    for r in R: print(f"{r[1]:24s} at {r[2]:5d},{r[3]:5d} strength {r[0]:5.1f}   whole picture {r[4]:.3f}")
    if len(rows) % 2: rows.append(np.zeros_like(rows[0]))
    if rows: cv2.imwrite(out, np.vstack([np.hstack(rows[i:i + 2]) for i in range(0, len(rows), 2)]))
