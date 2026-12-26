"""walk.py OUT.json FOLDER [step=25] [from=0] [to=99999] [both] [ev=-2.6] [pitch=-.06]   camera list along plan.LOOP at eye height.   or  spots="name:x,y,tx,ty[,h];..."
walk.py sheet FOLDER OUT.jpg name...   contact sheet"""
import sys, os, json, math, glob; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(H))); sys.path.insert(0, R + "/world"); import plan
if sys.argv[1] == "sheet":
    from PIL import Image, ImageDraw
    fs = sys.argv[4:] or sorted(glob.glob(sys.argv[2] + "/*.png")); fs = [f if os.path.exists(f) else f"{sys.argv[2]}/{f}.png" for f in fs]; n = 2 if len(fs) <= 6 else 3; W, Q = (960, 540) if n == 2 else (640, 360); o = Image.new("RGB", (n * W, Q * -(-len(fs) // n)))
    for i, f in enumerate(fs):
        if os.path.exists(f): o.paste(Image.open(f).convert("RGB").resize((W, Q), Image.LANCZOS), (i % n * W, i // n * Q)); ImageDraw.Draw(o).text((i % n * W + 8, i // n * Q + 8), os.path.basename(f)[:-4], fill="red", font_size=18)
    o.save(sys.argv[3], quality=88); sys.exit()
kv = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a); step, ev, S = float(kv.get("step", 25)), float(kv.get("ev", -2.6)), []; P, cs = plan._along(plan.LOOP); pit = float(kv.get("pitch", -.06))
if "spots" in kv:
    for q in kv["spots"].split(";"): n, v = q.split(":"); v = [float(a) for a in v.split(",")]; h = v[4] if len(v) > 4 else 1.68; z = plan.surface(v[0], v[1]) + h; zt = plan.surface(v[2], v[3]) + (v[5] if len(v) > 5 else 1.4); S.append(dict(name=n, pos=[v[0], v[1], z], fwd=[v[2] - v[0], v[3] - v[1], zt - z], up=[0, 0, 1], hfov=78, ev=ev))
else:
    import numpy as np; s = float(kv.get("from", 3))
    f = lambda t: (float(np.interp(t % cs[-1], cs, P[:, 0])), float(np.interp(t % cs[-1], cs, P[:, 1])))
    while s < min(cs[-1] - 2, float(kv.get("to", 1e9))):
        x, y = f(s); a, b = f(s + 6), f(s - 6)
        for t, m in ((a, "a"), (b, "b"))[: 2 if "both" in sys.argv else 1]: l = math.hypot(t[0] - x, t[1] - y); S.append(dict(name=f"{int(s):04d}{m}", pos=[x, y, plan.surface(x, y) + 1.68], fwd=[(t[0] - x) / l, (t[1] - y) / l, pit], up=[0, 0, 1], hfov=78, ev=ev))
        s += step
os.makedirs(sys.argv[2], exist_ok=True); json.dump(dict(out=os.path.abspath(sys.argv[2]).replace("\\", "/"), settle=int(kv.get("settle", 240)), measure=int(kv.get("measure", 20)), shots=[dict(S[0], name="_warm")] + S), open(sys.argv[1], "w")); print(len(S), "shots")
