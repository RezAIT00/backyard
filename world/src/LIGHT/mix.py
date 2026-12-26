"""mix.py SHOP EV out.jpg [boost ...]    path traced pictures of ref.py through the film's eye: one column per lamp boost, one row per camera. EV "eye" = what the film's eye would choose"""
import sys, os, numpy as np, cv2; R = "C:/Backyard/"; sys.path.insert(0, R + "source-repo/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/post"); sys.dont_write_bytecode = True
import eye, adapt, exrio; adapt.write = adapt.refresh = lambda: None; exrio.BPY = "C:/Users/you/AppData/Local/Programs/Blender/blender-5.2.1-windows-x64/5.2/python/bin/python.exe"
# never run post/still.py or post/adapt.py of source-repo by hand: they rewrite core/eye.json (happened 25 Dec 08:18)
def rd(f): return np.array(exrio.read(f)[0], np.float32)
def see(rgb, ev=None): st = adapt.still_state(rgb, 78.0, ev, None, 1, 0.0, True); return eye.finish(rgb, st), st
if __name__ == "__main__":
    S, ev, out = sys.argv[1:4]; B = [float(x) for x in sys.argv[4:]] or [0, 6, 24]; D = R + f"checks/LIGHT/ref_{S}/"; rows = []
    for n in ("door", "back", "veg", "right", "low"):
        d = rd(D + n + "_day.exr"); l = rd(D + n + "_lamp.exr") if os.path.exists(D + n + "_lamp.exr") else d * 0; r = []
        for b in B:
            y, st = see(d + b * l, None if ev == "eye" else float(ev)); t = st.get("ev") if isinstance(st, dict) else getattr(st, "ev", 0); y = y[0] if isinstance(y, tuple) else y; im = np.clip(np.rint(y[:, :, ::-1] * 255), 0, 255).astype(np.uint8).copy(); cv2.putText(im, f"{n} lamps x{b:g} ev {t if t is not None else 0:.2f}", (8, 20), 0, .55, (60, 60, 255), 1, cv2.LINE_AA); r.append(im)
        print(n, "daylight mean", d.mean((0, 1)).round(3), "lamps x1", l.mean((0, 1)).round(4), "share of lamps at x24: %.0f %%" % (100 * 24 * l.mean() / (24 * l.mean() + d.mean()))); rows.append(np.hstack(r))
    cv2.imwrite(out, np.vstack(rows), [1, 90])
