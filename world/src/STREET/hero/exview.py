"""exview.py SHOTS.json NAME[,NAME..] OUT.jpg [step=16 256] [zoom=NAME:x:y:w] : draws the exported triangles (unreal/export) from the cameras of a picture list, rounded to 1/step cm as Nanite does it (0 = not rounded). Seconds instead of a queue turn"""
import sys, os, json, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import gl
EXP = os.path.join(H, "../../../../unreal/export/"); ROUGH = dict(glass=.05)
def load(A, c, R, step):
    J = json.load(open(EXP + A + ".json")); out = []; f = open(EXP + A + ".bin", "rb")
    for r in J["meshes"]:
        if "at" not in r: continue
        at = np.array(r["at"]); s = np.array(r.get("size", [1e4] * 3)) * 100
        f.seek(r["off"]); nv, nt = r["nv"], r["nt"]; P = np.fromfile(f, np.float32, nv * 3).reshape(-1, 3); lo, hi = P.min(0) + at, P.max(0) + at
        if (np.maximum(np.maximum(lo - c, c - hi), 0) ** 2).sum() ** .5 > R: continue
        I = np.fromfile(f, np.int32, nt * 3).reshape(-1, 3); N = np.fromfile(f, np.float32, nt * 9).reshape(-1, 3, 3); np.fromfile(f, np.float32, nt * 6); C = np.fromfile(f, np.float32, nt * 12).reshape(-1, 3, 4)[..., :3]; S = np.fromfile(f, np.int32, nt)
        if step: P = np.round(P * step) / step
        T = P[I] + at; k = (np.maximum(np.maximum(T.min(1) - c, c - T.max(1)), 0) ** 2).sum(1) ** .5 < R; gl_ = np.array([q[0] == "glass" for q in r["slots"]])[S]; k &= ~gl_
        if k.any(): Y = np.array([.01, -.01, .01]); out.append((T[k] * Y, N[k] * [1, -1, 1], C[k], C[k][..., :2] * 0, None, .5, 0, 1))
    return out
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if "=" not in x]; kv = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x); L = {s["name"].split("_", 1)[-1]: s for s in (lambda j: j["shots"] if isinstance(j, dict) else j)(json.load(open(a[0])))}; V = []; R = float(kv.get("r", 150)); areas = kv.get("areas", "HH_S5,STREET").split(","); steps = [int(x) for x in kv.get("step", "16,256").split(",")]
    import cv2; rows = []
    for n in a[1].split(","):
        s = L[n]; p = np.array(s["pos"]); w = np.array(s["fwd"]); row = []
        for st in steps:
            B = [b for A in areas for b in load(A, p * [100, -100, 100], R, st)]; gl.draw(B, [(*p, *(p + w), float(kv.get("fov", s["hfov"])))], a[2], cols=1, size=(int(kv.get("px", 960)), int(kv.get("px", 960)) * 9 // 16)); i = cv2.imread(a[2]); cv2.putText(i, f"{n} step 1/{st} cm", (8, 26), 0, .8, (0, 0, 255), 2); row.append(i)
        rows.append(np.hstack(row))
    cv2.imwrite(a[2], np.vstack(rows), [1, 92])
